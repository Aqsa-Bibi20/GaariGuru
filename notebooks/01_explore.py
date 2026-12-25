import glob
import pandas as pd

path = glob.glob("data/raw/pakwheels*.csv")[0]
df = pd.read_csv(path)

print(df.shape)
df.info()
print(df.head())
print(df.isnull().sum())
print("---- NEW CHECKS ----")
pd.set_option("display.float_format", "{:,.0f}".format)

print("Same link:", df["link"].duplicated().sum())
cols = df.columns.drop(["listing_id", "link"])
print("Same details:", df.duplicated(subset=cols).sum())

print(df[["year", "price_pkr", "mileage_km", "engine_cc"]].describe())
print(df[df["engine_cc"].isnull()]["fuel_type"].value_counts(dropna=False))
print("---- SUSPICIOUS ----")
show = ["brand", "model", "year", "price_pkr", "mileage_km", "engine_cc", "fuel_type"]

high = df[df["mileage_km"] > 500000]
small = df[df["engine_cc"] < 600]

print("High mileage:", len(high))
print(high[show].head(10).to_string())
print("Small engine:", len(small))
print(small[show].head(10).to_string())