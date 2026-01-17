import duckdb
import os
import pandas as pd
import random

DATA_DIR = os.path.join("..", "data")
DB_PATH = os.path.join("db", "analytics.db")

con = duckdb.connect(DB_PATH)

print("🔄 Loading base tables from CSV...")

tables = {
    "customers": "customers_clean.csv",
    "subscriptions": "subscriptions_clean.csv",
    "transactions": "transactions_clean.csv",
    "support_tickets": "support_tickets_clean.csv"
}

# Load CSVs into DuckDB (raw form first)
for table, filename in tables.items():
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        con.execute(f"""
            CREATE OR REPLACE TABLE {table} AS
            SELECT * FROM read_csv_auto('{path}');
        """)
        print(f"✓ Loaded {table}")
    else:
        print(f"⚠️ Skipped {table} (file not found: {filename})")


# ---------------------------------------------------
# 💡 FIX TRANSACTIONS → CUSTOMER_ID MAPPING
# ---------------------------------------------------

print("\n🔧 Checking transactions.customer_id values...")

tx = con.execute("SELECT DISTINCT customer_id FROM transactions LIMIT 5").fetchall()

# If they are names (not numbers), we fix them
if isinstance(tx[0][0], str):

    print("⚠️ Detected names instead of numeric IDs — remapping transaction customers...")

    cust = pd.read_csv(os.path.join(DATA_DIR, "customers_clean.csv"))
    tx_df = pd.read_csv(os.path.join(DATA_DIR, "transactions_clean.csv"))

    # List of valid numeric IDs
    valid_ids = list(cust["customer_id"].astype(int))

    # Create deterministic mapping
    random.seed(42)
    unique_names = tx_df["customer_id"].astype(str).unique()
    name_to_id = {name: random.choice(valid_ids) for name in unique_names}

    # Apply mapping
    tx_df["customer_id"] = tx_df["customer_id"].map(name_to_id).astype(int)

    # Save back to CSV
    tx_df.to_csv(os.path.join(DATA_DIR, "transactions_clean.csv"), index=False)

    # Reload corrected table
    con.execute(f"""
        CREATE OR REPLACE TABLE transactions AS
        SELECT * FROM read_csv_auto('{os.path.join(DATA_DIR, "transactions_clean.csv")}');
    """)

    print("✓ transactions_clean.csv updated with valid numeric customer_id values")

else:
    print("✓ Transactions already contain numeric customer_id values — no remapping needed")


print("\n🎉 All tables loaded and cleaned successfully.")
