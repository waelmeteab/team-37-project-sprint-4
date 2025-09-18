# SQL Query Generator with Agentic RAG on Northwind Database

## 📖 Description
This project provides a natural language interface to query the **Northwind SQLite database**.  
Using **LangChain Agents** with **RAG (Retrieval-Augmented Generation)**, the system converts user questions in plain English into SQL queries and executes them on the Northwind dataset.

The system consists of:
- **Agent 1: SQL Analyst Agent** → Executes SQL queries and returns results.
- **Agent 2: NL-to-SQL Generator Agent** → Converts natural language questions into SQL using schema-aware RAG with FAISS/Chroma.

This helps business analysts get insights without writing SQL manually.

---

## ⚙️ Technologies Used
- Python 3.10+  
- LangChain (agents, memory, RAG)  
- OpenAI or Gemini API (LLMs)  
- SQLite (Northwind sample database)  
- FAISS / Chroma (vector store for schema retrieval)  
- Streamlit (optional UI)

---

## 📂 Project Structure
```
northwind_agents/
│── agents/
│    ├── sql_agent.py
│    ├── nl2sql_agent.py
│── core/
│    ├── llm.py
│── data/
│    ├── northwind.db
│── app.py
│── requirements.txt
│── README.txt
```

---

## 🚀 Setup Instructions

### 1. Clone the project & create virtual environment
```bash
cd ~/Desktop
git clone <repo-url> northwind_agents
cd northwind_agents
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate    # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Keys
Edit `.env` file in the project root and add your API key:
```
OPENAI_API_KEY=your-openai-key
# or for Gemini
GOOGLE_API_KEY=your-gemini-key
```

### 4. Ensure database is available
Place `northwind.db` inside the `data/` folder.  
You can download the Northwind sample DB from:
https://github.com/jpwhite3/northwind-SQLite3

### 5. Run the project
```bash
PYTHONPATH=$(pwd) python app.py
```

---

## 🧑‍💻 Usage

When running, the console shows:
```
Northwind — NL to SQL (Agentic RAG)
Provider: Gemini | Model: gemini-1.5-flash
Type 'exit' to quit.

Examples:
 - Which customers ordered the most in 1997?
 - What are the top 3 selling product categories in France?
 - How many suppliers are based in the UK?
 - What is the total revenue in Q2 1997?
```

You can type your questions in natural language, and the system will:
1. Retrieve schema info from the vector database (FAISS/Chroma).
2. Generate the SQL query.
3. Execute the query and display results.

---

## ✅ Example Queries
- Which customers ordered the most in 1997?  
- What are the top 3 selling product categories in France?  
- How many suppliers are based in the UK?  
- Show top 5 countries by total sales.  
- Revenue breakdown by category and quarter.

---

## 🎯 Notes
- If you use **Gemini**, ensure that the **Generative Language API** is enabled in Google Cloud Console.  
- If quota limits are hit, switch provider in `.env` to another LLM.  
- For a web UI, you can build a Streamlit app in `ui/streamlit_app.py`.

---

## 📌 Author
Developed as an AI Assistant project using **LangChain Agents + RAG** for SQL query generation on the **Northwind Database**.
