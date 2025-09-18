# core/rag.py
import os
from typing import List
from dotenv import load_dotenv
from langchain.schema import Document
from langchain_community.vectorstores import DocArrayInMemorySearch
from core.llm import make_embeddings

load_dotenv()

SCHEMA_FILES = [
    "data/schema_customers.md",
    "data/schema_orders.md",
    "data/schema_orderdetails.md",
    "data/schema_products.md",
    "data/schema_suppliers.md",
    "data/schema_employees.md",
    "data/schema_shippers.md",
    "data/schema_categories.md",
]

def ensure_schema_docs():
    """Create minimal schema docs if missing."""
    templates = {
        "data/schema_customers.md": "# customers\n\nColumns: CustomerID, CompanyName, ContactName, Country",
        "data/schema_orders.md": "# orders\n\nColumns: OrderID, CustomerID, EmployeeID, OrderDate, ShipCountry",
        "data/schema_orderdetails.md": "# order_details\n\nColumns: OrderID, ProductID, UnitPrice, Quantity, Discount",
        "data/schema_products.md": "# products\n\nColumns: ProductID, ProductName, SupplierID, CategoryID, UnitPrice, UnitsInStock",
        "data/schema_suppliers.md": "# suppliers\n\nColumns: SupplierID, CompanyName, Country",
        "data/schema_employees.md": "# employees\n\nColumns: EmployeeID, LastName, FirstName, Title, Country",
        "data/schema_shippers.md": "# shippers\n\nColumns: ShipperID, CompanyName, Phone",
        "data/schema_categories.md": "# categories\n\nColumns: CategoryID, CategoryName, Description",
    }
    os.makedirs("data", exist_ok=True)
    for path, content in templates.items():
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

def build_retriever():
    """Build a simple in-memory retriever from schema markdown files."""
    ensure_schema_docs()
    docs: List[Document] = []
    for p in SCHEMA_FILES:
        with open(p, "r", encoding="utf-8") as f:
            docs.append(Document(page_content=f.read(), metadata={"source": p}))
    embeddings = make_embeddings()
    store = DocArrayInMemorySearch.from_documents(docs, embeddings)
    return store.as_retriever(k=4)

def get_schema_string() -> str:
    """Return a concatenated schema description string."""
    ensure_schema_docs()
    chunks = []
    for p in SCHEMA_FILES:
        with open(p, "r", encoding="utf-8") as f:
            chunks.append(f"--- {p} ---\n{f.read()}")
    return "\n\n".join(chunks)