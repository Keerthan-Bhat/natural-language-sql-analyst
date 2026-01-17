from fastapi import FastAPI
from pydantic import BaseModel
import duckdb
import subprocess
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Enable CORS (must be AFTER creating app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------
# DB CONNECTION
# ------------------
con = duckdb.connect("db/analytics.db")

# ------------------
# OLLAMA CALLER
# ------------------
def ask_ollama(prompt: str):
    result = subprocess.run(
        ["ollama", "run", "mistral"],
        input=prompt.encode("utf-8"),
        stdout=subprocess.PIPE
    )
    return result.stdout.decode("utf-8")


# ------------------
# SQL CLEANER
# ------------------
def clean_sql(text: str):
    text = text.strip()

    # remove markdown fences
    if text.startswith("```"):
        text = text.replace("```sql", "").replace("```", "").strip()

    # remove comments
    lines = [l for l in text.splitlines() if not l.strip().startswith("--")]
    return " ".join(lines).strip()


# ------------------
# AUTO-FIX: ambiguous column names
# ------------------
import re

def retry_disambiguate(sql: str):
    fixes = {
        # ---- country ----
        " GROUP BY country": " GROUP BY customers.country",
        " group by country": " GROUP BY customers.country",
        " SELECT country": " SELECT customers.country",
        " select country": " select customers.country",
        " country,": " customers.country ",

        # ---- city ----
        " GROUP BY city": " GROUP BY customers.city",
        " group by city": " GROUP BY customers.city",
        " SELECT city": " SELECT customers.city",
        " select city": " select customers.city",
        " city,": " customers.city ",
    }

    for bad, good in fixes.items():
        sql = sql.replace(bad, good)

    # 🔹 FIX missing comma after first SELECT column
    sql = re.sub(
        r"(SELECT\s+[\w\.]+)\s+(SUM|AVG|COUNT|MIN|MAX)\(",
        r"\1, \2(",
        sql,
        flags=re.IGNORECASE
    )

    # 🔹 Handle aliases (customers c)
    if " customers c" in sql.lower() or " customers as c" in sql.lower():
        sql = sql.replace("customers.", "c.")

    return sql



    # 🔹 If aliases are used, switch customers → c
    if " customers c" in sql.lower() or " customers as c" in sql.lower():
        sql = sql.replace("customers.", "c.")

    return sql

# ------------------
# RESULT EXPLANATION
# ------------------
def explain_result(question: str, rows):
    if not rows:
        return "No data found for this query."

    first = rows[0]

    # purchase totals
    if "total_purchase_amount" in first and "country" in first:
        top = max(rows, key=lambda r: r["total_purchase_amount"])
        return (
            f"The highest total purchase amount is in {top['country']} "
            f"with {round(top['total_purchase_amount'], 2)}."
        )

    # fallback generic
    return "Query executed successfully — results shown."


# ------------------
# CHART HINT BUILDER
# ------------------
def build_chart_meta(rows):
    if not rows:
        return None

    sample = rows[0]

    # bar by country totals
    if "country" in sample and "total_purchase_amount" in sample:
        return {"type": "bar", "x": "country", "y": "total_purchase_amount"}

    # numeric aggregates
    for k, v in sample.items():
        if isinstance(v, (int, float)):
            return {"type": "bar", "x": None, "y": k}

    return None


# ------------------
# MODELS
# ------------------
class Question(BaseModel):
    question: str


# ------------------
# BASIC ROUTES
# ------------------
@app.get("/")
def health_check():
    return {"status": "ok"}


@app.get("/tables")
def list_tables():
    t = con.execute("SHOW TABLES").fetchall()
    return {"tables": [r[0] for r in t]}


@app.get("/query")
def run_query(sql: str):
    try:
        rows = con.execute(sql).fetchdf().to_dict(orient="records")
        return {"rows": rows}
    except Exception as e:
        return {"error": str(e)}


# ------------------
# NL → SQL ENDPOINT
# ------------------
@app.post("/nl-query")
def nl_query(payload: Question):
    question = payload.question

    prompt = f"""
You are a text-to-SQL assistant. Return ONLY SQL.
Database tables:
- customers(customer_id, first_name, last_name, city, country)
- subscriptions(customer_id, contract, churn, monthly_charge, tenure_months)
- transactions(transaction_id, customer_id, product_category, purchase_amount, transaction_date)

User question: {question}

Write a valid SQL query for DuckDB. Do not explain, just output SQL.
"""

    raw_sql = ask_ollama(prompt)
    sql = clean_sql(raw_sql)

    # --- first execution attempt
    try:
        rows = con.execute(sql).fetchdf().to_dict(orient="records")
        return {
            "sql": sql,
            "rows": rows,
            "explanation": explain_result(question, rows),
            "chart": build_chart_meta(rows)
        }

    except Exception as e:
        err = str(e)

        # --- retry on ambiguous column errors
        if "Ambiguous reference to column name" in err:
            fixed_sql = retry_disambiguate(sql)
            try:
                rows = con.execute(fixed_sql).fetchdf().to_dict(orient="records")
                return {
                    "sql": fixed_sql,
                    "rows": rows,
                    "note": "auto-fixed ambiguous column",
                    "explanation": explain_result(question, rows),
                    "chart": build_chart_meta(rows)
                }
            except Exception as e2:
                return {"sql": fixed_sql, "error": str(e2)}

        # final failure
        return {"sql": sql, "error": err}

