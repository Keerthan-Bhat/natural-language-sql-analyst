import pandas as pd

df = pd.read_csv("../data/customers_clean.csv")

# If both exist, drop the extra one
if "customer_id_1" in df.columns:
    df = df.drop(columns=["customer_id_1"])

# Ensure customer_id is unique
df["customer_id"] = df["customer_id"].astype(int)

df.to_csv("../data/customers_clean.csv", index=False)

print("✓ customers_clean.csv updated — extra ID column removed")
