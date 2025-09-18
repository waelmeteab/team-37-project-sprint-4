# ui/streamlit_app.py
# -------------------
# Streamlit GUI for Northwind NL2SQL (Agentic RAG)
# Works with your existing project structure:
# - core/llm.py       -> make_llm()
# - agents/nl2sql_agent.py -> build_light_retriever(db_path) and nl_to_sql(question, retriever, llm)
# - agents/sql_agent.py    -> run_sql(db_path, sql)
#
# Usage:
#   streamlit run ui/streamlit_app.py

import os
import sys
from pathlib import Path
import time

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

# Make repo importable when running "streamlit run" from project root
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# ---- Project imports (must exist) ----
try:
    from core.llm import make_llm
except Exception as e:
    st.error(f"[ImportError] Cannot import core.llm.make_llm: {e}")
    st.stop()

try:
    # Expecting functions from your earlier steps:
    # - build_light_retriever(db_path) -> retriever
    # - nl_to_sql(question, retriever, llm) -> {"sql": "...", "reasoning": "..."}
    from agents.nl2sql_agent import build_light_retriever, nl_to_sql
except Exception as e:
    st.error(f"[ImportError] Cannot import agents.nl2sql_agent: {e}")
    st.stop()

try:
    # - run_sql(db_path, sql) -> pandas.DataFrame
    from agents.sql_agent import run_sql
except Exception as e:
    st.error(f"[ImportError] Cannot import agents.sql_agent.run_sql: {e}")
    st.stop()


# ---------- Helpers ----------
def find_db_path() -> Path:
    """
    Locate northwind.db in common locations:
    - ./northwind.db
    - ./data/northwind.db
    - ../data/northwind.db
    """
    candidates = [
        ROOT / "northwind.db",
        ROOT / "data" / "northwind.db",
        ROOT.parent / "data" / "northwind.db",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def init_session_state():
    if "chat" not in st.session_state:
        st.session_state.chat = []
    if "retriever" not in st.session_state:
        st.session_state.retriever = None
    if "llm_ready" not in st.session_state:
        st.session_state.llm_ready = False


# ---------- UI ----------
st.set_page_config(
    page_title="Northwind — NL2SQL (Agentic RAG)",
    page_icon="📊",
    layout="wide",
)

load_dotenv(override=True)
init_session_state()

st.title("Northwind — NL2SQL (Agentic RAG) 📊")
st.caption("Ask business questions in English → get SQL + results. Powered by a lightweight Agentic RAG.")

with st.sidebar:
    st.header("⚙️ Settings")

    # Provider and keys
    provider = st.selectbox("LLM Provider", ["OpenAI", "Gemini"], index=0)
    if provider == "OpenAI":
        default_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        st.text_input("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY", ""), type="password", key="openai_key")
        st.text_input("Model", value=default_model, key="openai_model")
    else:
        default_model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        st.text_input("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY", ""), type="password", key="gemini_key")
        st.text_input("Model", value=default_model, key="gemini_model")

    # DB path
    autodetected = find_db_path()
    db_path_str = st.text_input(
        "SQLite file (northwind.db)",
        value=str(autodetected) if autodetected else ""
    )

    # Build LLM
    if st.button("Initialize LLM & Retriever", use_container_width=True):
        # Export env for llm factory
        if provider == "OpenAI":
            if st.session_state.openai_key:
                os.environ["OPENAI_API_KEY"] = st.session_state.openai_key
            os.environ["OPENAI_MODEL"] = st.session_state.openai_model
            os.environ["PROVIDER"] = "openai"
        else:
            if st.session_state.gemini_key:
                os.environ["GOOGLE_API_KEY"] = st.session_state.gemini_key
            os.environ["GEMINI_MODEL"] = st.session_state.gemini_model
            os.environ["PROVIDER"] = "gemini"

        try:
            llm = make_llm()
            st.session_state.llm_ready = True
            st.success(f"LLM ready ({provider})")
        except Exception as e:
            st.session_state.llm_ready = False
            st.error(f"LLM init failed: {e}")

        # Retriever
        try:
            if not db_path_str or not Path(db_path_str).exists():
                raise FileNotFoundError("northwind.db not found. Please set a valid path.")
            retriever = build_light_retriever(db_path_str)
            st.session_state.retriever = retriever
            st.success("Retriever ready (lightweight schema retriever)")
        except Exception as e:
            st.session_state.retriever = None
            st.error(f"Retriever init failed: {e}")

    st.markdown("---")
    st.subheader("Examples")
    st.code(
        "Which customers ordered the most in 1997?\n"
        "What are the top 3 selling product categories in France?\n"
        "How many suppliers are based in the UK?\n"
        "What is the total revenue in Q2 1997?\n"
        "Show top 5 countries by total sales"
    )

# Chat area
col_left, col_right = st.columns([0.55, 0.45])

with col_left:
    st.subheader("💬 Ask a question")
    question = st.text_input("Your question", placeholder="Which customers ordered the most in 1997?")

    run_clicked = st.button("Run Query", type="primary")
    if run_clicked:
        if not st.session_state.llm_ready:
            st.error("Please initialize the LLM & Retriever from the sidebar first.")
        elif not st.session_state.retriever:
            st.error("Retriever is not ready.")
        elif not question.strip():
            st.warning("Please enter a question.")
        else:
            # 1) NL -> SQL (with RAG context)
            with st.spinner("Generating SQL from your question..."):
                try:
                    llm = make_llm()
                    out = nl_to_sql(question, st.session_state.retriever, llm)
                    sql = out.get("sql", "").strip()
                    reasoning = out.get("reasoning", "")
                except Exception as e:
                    st.error(f"NL-to-SQL failed: {e}")
                    sql, reasoning = "", ""

            # 2) Show SQL & reasoning
            if sql:
                st.success("SQL generated successfully.")
                st.code(sql, language="sql")
                if reasoning:
                    with st.expander("Why this SQL? (reasoning)"):
                        st.write(reasoning)

                # 3) Run SQL
                with st.spinner("Running SQL..."):
                    try:
                        df = run_sql(db_path_str, sql)
                        if isinstance(df, pd.DataFrame) and not df.empty:
                            st.dataframe(df, use_container_width=True)
                            st.toast(f"Returned {len(df)} rows.", icon="✅")
                        else:
                            st.info("Query ran, but no rows returned.")
                    except Exception as e:
                        st.error(f"SQL execution error: {e}")

                # Save to history
                st.session_state.chat.append({
                    "question": question,
                    "sql": sql,
                    "reasoning": reasoning,
                    "timestamp": time.time()
                })
            else:
                st.error("Failed to generate SQL. Check logs / retriever context / API limits.")

with col_right:
    st.subheader("🧠 History")
    if st.session_state.chat:
        for i, item in enumerate(reversed(st.session_state.chat), start=1):
            st.markdown(f"**Q{i}:** {item['question']}")
            st.code(item["sql"], language="sql")
            if item.get("reasoning"):
                with st.expander("Reasoning"):
                    st.write(item["reasoning"])
            st.markdown("---")
    else:
        st.caption("No questions yet. Run your first query!")