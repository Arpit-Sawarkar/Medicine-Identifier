import sqlite3
from pathlib import Path
import pandas as pd
data = Path(__file__).resolve().parent / "data"
df = pd.read_csv(data / "medicine_data.csv")
df.columns = df.columns.str.strip()
df = df.rename(columns={
    "sub_category": "category",
    "product_price": "price",
    "product_manufactured": "manufacturer",
    "medicine_desc": "description",})
columns = ["product_name", "salt_composition", "manufacturer", "price",
           "category", "description", "side_effects", "drug_interactions"]
conn = sqlite3.connect(data / "medicine_catalog.db")
df[columns].to_sql("medicines", conn, if_exists="replace", index=False)
conn.close()
print("Database ban gaya:", len(df), "medicines")