# Natural-Language SQL Analyst 🧠📊

An AI-powered analytics application that allows users to ask **natural-language questions** about structured data and automatically converts them into **SQL queries**, executes them, and visualizes results with charts and tables.

---

## 🚀 Features

* 🔤 **Natural Language → SQL** using LLM (Ollama + Mistral)
* 🧠 **Schema-aware query generation**
* 🛠️ **Automatic SQL error fixing** (ambiguous columns, missing commas, aliases)
* 📊 **Dynamic charts** (bar / line) using Chart.js
* 🧾 **Tabular query results**
* 📜 **Query history with timestamps**
* 🧹 **Clear query history**
* ⬇️ **Download results as CSV**
* 🔒 **Read-only analytics (safe mode)**

---

## 🏗️ Tech Stack

### Backend

* **Python**
* **FastAPI**
* **DuckDB**
* **Ollama (Mistral LLM)**

### Frontend

* **React (Vite)**
* **Chart.js**
* **Axios**
* **Custom dark UI**

---

## 📁 Project Structure

```
natural-language-sql-analyst/
│
├── backend/
│   ├── app.py
│   ├── load_data.py
│   ├── fix_customer_id.py
│   ├── requirements.txt
│   └── db/analytics.db
│
├── data/
│   ├── customers_clean.csv
│   ├── transactions_clean.csv
│   ├── subscriptions_clean.csv
│   └── support_tickets_clean.csv
│
├── nl-sql-ui/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

## 🧪 Example Questions

* How many customers do we have?
* What is the total purchase amount by country?
* How many customers are there in each country?
* Show average purchase amount by product category
* What is the churn count by contract type?

---

## ⚙️ How to Run Locally

### 1️⃣ Start Ollama

```bash
ollama run mistral
```

---

### 2️⃣ Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload
```

Backend runs at:
👉 `http://127.0.0.1:8000`

---

### 3️⃣ Frontend Setup

```bash
cd nl-sql-ui
npm install
npm run dev
```

Frontend runs at:
👉 `http://localhost:5173`

---

## 📊 Demo Workflow

1. Enter a natural language question
2. LLM generates SQL
3. SQL is auto-validated & fixed
4. Query runs on DuckDB
5. Results displayed as:

   * SQL
   * Explanation
   * Chart
   * Table
6. Queries saved in history
7. Results downloadable as CSV

---

## 🎯 Use Cases

* Business analytics dashboards
* Data exploration for non-technical users
* AI-assisted reporting tools
* Final-year / capstone projects
* Portfolio & interview showcase

---

## 🏆 Highlights

* No manual SQL writing required
* Handles multi-table joins
* Robust against LLM SQL mistakes
* Clean UI with real analytics feel

---

## 📌 Future Improvements

* Authentication & user accounts
* Saved dashboards
* Query suggestions
* Role-based access
* Cloud deployment

---

## 👤 Author

**Keerthan Bhat**

---

⭐ If you like this project, feel free to star the repository!
