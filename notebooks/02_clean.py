import glob
import numpy as np
import pandas as pd

path = glob.glob("data/raw/pakwheels*.csv")[0]
df = pd.read_csv(path)

# 1. Impossible values ko khali karo
df.loc[df["mileage_km"] > 500000, "mileage_km"] = np.nan
df.loc[df["engine_cc"] < 600, "engine_cc"] = np.nan

# 2. "Santa" + "Fe" ko theek karo
santa = (df["brand"] == "Hyundai") & (df["model"] == "Santa")
df.loc[santa, "model"] = "Santa Fe"
df.loc[santa, "variant"] = df.loc[santa, "variant"].str.replace(r"^Fe\b", "", regex=True).str.strip()

# 3. Khali text ko "Unknown" likho
for col in ["variant", "fuel_type"]:
    df[col] = df[col].replace("", np.nan).fillna("Unknown")

df.to_csv("data/processed/cars_clean.csv", index=False)
print("Saved:", df.shape)
print("Santa Fe rows:", santa.sum())
print(df[["mileage_km", "engine_cc"]].isnull().sum())