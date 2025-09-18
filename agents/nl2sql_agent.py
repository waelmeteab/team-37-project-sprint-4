"""
agents/nl2sql_agent.py
----------------------
Agent 2: NL-to-SQL Generator Agent
- Uses lightweight retriever (FAISS/Chroma not mandatory here)
- Maps natural language questions → SQL queries
"""

import os
from typing import Dict, Any

from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import Document


# ------------------ Retriever ------------------
def build_light_retriever(db_path: str):
    """
    Very lightweight retriever that simply returns the schema
    description as context (instead of FAISS/Chroma).
    This avoids import errors for docarray/chroma/faiss.
    """
    schema_text = """
    Tables in Northwind:
    - Customers(CustomerID, CompanyName, ContactName, Country, City)
    - Orders(OrderID, CustomerID, EmployeeID, OrderDate, ShipperID)
    - OrderDetails(OrderDetailID, OrderID, ProductID, Quantity, UnitPrice)
    - Products(ProductID, ProductName, SupplierID, CategoryID, Unit, Price)
    - Suppliers(SupplierID, CompanyName, ContactName, Country)
    - Employees(EmployeeID, LastName, FirstName, Title, HireDate, Country)
    - Shippers(ShipperID, ShipperName, Phone)
    - Categories(CategoryID, CategoryName, Description)
    """
    # Just wrap schema into a Document so interface matches retriever
    return SimpleRetriever([Document(page_content=schema_text)])


class SimpleRetriever:
    """A fake retriever that always returns fixed docs (schema)."""

    def __init__(self, docs):
        self.docs = docs

    def get_relevant_documents(self, query: str):
        return self.docs

    # new API invoke
    def invoke(self, query: str):
        return self.docs


# ------------------ NL → SQL ------------------
def make_llm():
    """Factory to create LLM client depending on PROVIDER env var."""
    provider = os.getenv("PROVIDER", "openai").lower()
    if provider == "openai":
        return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)
    elif provider == "gemini":
        return ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"), temperature=0
        )
    else:
        raise ValueError(f"Unknown provider {provider}")


def nl_to_sql(question: str, retriever, llm=None) -> Dict[str, Any]:
    """
    Convert natural language question into SQL string.
    Returns: {"sql": "...", "reasoning": "..."}
    """
    if llm is None:
        llm = make_llm()

    # Retrieve context (schema docs)
    context_docs = retriever.get_relevant_documents(question)
    context_text = "\n".join([d.page_content for d in context_docs])

    system_prompt = f"""
    You are an expert SQL query generator for the Northwind SQLite database.
    Use the following schema context to avoid hallucinations:
    {context_text}

    Rules:
    - Only generate valid SQL for SQLite.
    - Do not invent columns or tables.
    - Return ONLY the SQL query, no explanation.
    """

    # Ask LLM to generate SQL
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ]
    resp = llm.invoke(messages)

    sql = resp.content.strip()

    return {"sql": sql, "reasoning": f"SQL generated from NL question: {question}"}