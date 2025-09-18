# app.py
import os, sqlite3, textwrap
from dataclasses import dataclass
from typing import List, Dict, Any
from dotenv import load_dotenv

from langchain_core.documents import Document

# LLM
from core.llm import make_llm
# NL2SQL
from agents.nl2sql_agent import generate_sql_from_question

# ---------------------------
# Simple keyword-based retriever (بدون تبعيات خارجية)
# ---------------------------

@dataclass
class SimpleKeywordRetriever:
    docs: List[Document]

    def invoke(self, query: str) -> List[Document]:
        q = (query or "").lower()
        # ترتيب بسيط حسب عدد الكلمات المشتركة
        scored = []
        for d in self.docs:
            content = d.page_content.lower()
            score = sum(1 for w in q.split() if w in content)
            scored.append((score, d))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [d for s, d in scored if s > 0][:5] or self.docs[:3]

# ---------------------------
# DB helpers
# ---------------------------

def find_db_path() -> str:
    candidates = [
        os.path.join(os.getcwd(), "northwind.db"),
        os.path.join(os.getcwd(), "data", "northwind.db"),
        os.path.join(os.getcwd(), "northwind.sqlite"),
        os.path.join(os.getcwd(), "data", "northwind.sqlite"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Could not find northwind.db (try putting it in project root or ./data/)")

def introspect_schema(db_path: str) -> List[Document]:
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY 1")]
    docs: List[Document] = []
    for t in tables:
        cols = list(cur.execute(f"PRAGMA table_info({t})"))
        cols_str = "\n".join([f"- {c[1]} ({c[2]})" for c in cols]) if cols else "- (no columns?)"
        content = f"Table: {t}\nColumns:\n{cols_str}"
        docs.append(Document(page_content=content, metadata={"table": t}))
    con.close()
    return docs

def run_sql(db_path: str, sql: str) -> List[Dict[str, Any]]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    try:
        cur.execute(sql)
        if cur.description:  # SELECT
            rows = cur.fetchall()
            return [dict(r) for r in rows]
        else:  # INSERT/UPDATE/DELETE
            con.commit()
            return [{"rows_affected": cur.rowcount}]
    finally:
        con.close()

def pretty_print(rows: List[Dict[str, Any]]) -> str:
    if not rows:
        return "(no rows)"
    # حوّل أول 50 صف فقط للاختصار
    rows = rows[:50]
    keys = list(rows[0].keys())
    widths = {k: max(len(k), max(len(str(r.get(k, ""))) for r in rows)) for k in keys}
    sep = " | ".join("-" * widths[k] for k in keys)
    head = " | ".join(k.ljust(widths[k]) for k in keys)
    body = "\n".join(" | ".join(str(r.get(k, "")).ljust(widths[k]) for k in keys) for r in rows)
    return f"{head}\n{sep}\n{body}"

# ---------------------------
# Main
# ---------------------------

def main():
    load_dotenv()
    llm = make_llm()
    db_path = find_db_path()
    docs = introspect_schema(db_path)
    retriever = SimpleKeywordRetriever(docs)

    print("\nNorthwind — NL to SQL (Agentic RAG — lightweight retriever)")
    provider = (os.getenv("PROVIDER") or "gemini").title()
    model = os.getenv("GEMINI_MODEL") if provider.lower() == "gemini" else os.getenv("OPENAI_MODEL")
    print(f"Provider: {provider} | Model: {model}")
    print("Type 'exit' to quit.\n")

    examples = [
        "Which customers ordered the most in 1997?",
        "What are the top 3 selling product categories in France?",
        "How many suppliers are based in the UK?",
        "What is the total revenue in Q2 1997?",
    ]
    print("Examples:")
    for e in examples:
        print(" -", e)
    print()

    while True:
        q = input("You: ").strip()
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            break

        try:
            sql = generate_sql_from_question(q, retriever=retriever, llm=llm)
            print("\n[SQL]")
            print(textwrap.dedent(sql).strip())

            rows = run_sql(db_path, sql)
            print("\n[Result]")
            print(pretty_print(rows))
            print()
        except Exception as e:
            print(f"\n[Error] {e}\n")

if __name__ == "__main__":
    main()