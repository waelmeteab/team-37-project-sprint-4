# core/sql_exec.py
import os
import sqlite3
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("NORTHWIND_DB", "./data/northwind.db")

BOOTSTRAP_SQL = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS customers (
  CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
  CompanyName TEXT, ContactName TEXT, Country TEXT
);
CREATE TABLE IF NOT EXISTS orders (
  OrderID INTEGER PRIMARY KEY AUTOINCREMENT,
  CustomerID INTEGER, EmployeeID INTEGER, OrderDate TEXT, ShipCountry TEXT,
  FOREIGN KEY(CustomerID) REFERENCES customers(CustomerID)
);
CREATE TABLE IF NOT EXISTS order_details (
  OrderID INTEGER, ProductID INTEGER, UnitPrice REAL, Quantity INTEGER, Discount REAL,
  PRIMARY KEY (OrderID, ProductID)
);
CREATE TABLE IF NOT EXISTS products (
  ProductID INTEGER PRIMARY KEY AUTOINCREMENT,
  ProductName TEXT, SupplierID INTEGER, CategoryID INTEGER, UnitPrice REAL, UnitsInStock INTEGER
);
CREATE TABLE IF NOT EXISTS categories (
  CategoryID INTEGER PRIMARY KEY AUTOINCREMENT,
  CategoryName TEXT, Description TEXT
);
CREATE TABLE IF NOT EXISTS suppliers (
  SupplierID INTEGER PRIMARY KEY AUTOINCREMENT,
  CompanyName TEXT, Country TEXT
);
CREATE TABLE IF NOT EXISTS employees (
  EmployeeID INTEGER PRIMARY KEY AUTOINCREMENT,
  LastName TEXT, FirstName TEXT, Title TEXT, Country TEXT
);
CREATE TABLE IF NOT EXISTS shippers (
  ShipperID INTEGER PRIMARY KEY AUTOINCREMENT,
  CompanyName TEXT, Phone TEXT
);
"""

SEED_SQL = """
INSERT INTO customers(CompanyName, ContactName, Country) VALUES
('Alfa Co', 'Alice', 'UK'),
('Beta GmbH', 'Bern', 'Germany'),
('Delta Marine', 'Dana', 'France');

INSERT INTO categories(CategoryName, Description) VALUES
('Beverages','Drinks'), ('Confections','Desserts');

INSERT INTO suppliers(CompanyName, Country) VALUES
('Nordic Foods','Sweden'), ('Euro Deli','France');

INSERT INTO products(ProductName,SupplierID,CategoryID,UnitPrice,UnitsInStock) VALUES
('Chai',1,1,18.0,39),
('Chang',1,1,19.0,17),
('Chocolate Biscuits',2,2,12.5,25);

INSERT INTO orders(CustomerID,EmployeeID,OrderDate,ShipCountry) VALUES
(1, 5, '2024-05-10','UK'),
(2, 5, '2024-06-15','Germany'),
(3, 6, '2023-04-01','France');

INSERT INTO order_details(OrderID,ProductID,UnitPrice,Quantity,Discount) VALUES
(1,1,18.0,20,0.0),
(2,2,19.0,10,0.05),
(3,3,12.5,15,0.0);
"""

def ensure_db():
    os.makedirs("data", exist_ok=True)
    create_seed = not os.path.exists(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.executescript(BOOTSTRAP_SQL)
    if create_seed:
        cur.executescript(SEED_SQL)
    con.commit()
    con.close()

def execute_sql(sql: str):
    ensure_db()
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        cur = con.execute(sql)
        if cur.description:  # SELECT
            rows = [dict(r) for r in cur.fetchall()]
            return rows
        else:
            con.commit()      # INSERT/UPDATE/DELETE
            return {"rows_affected": cur.rowcount}
    finally:
        con.close()