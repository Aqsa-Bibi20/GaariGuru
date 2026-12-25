import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/processed/cars_clean.csv")
os.makedirs("docs/eda", exist_ok=True)
df["price_lakh"] = df["price_pkr"] / 100000

# Graph 1: price distribution
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
sns.histplot(df["price_lakh"], bins=50, ax=ax[0])
ax[0].set_title("Price (lakh PKR)")
sns.histplot(df["price_lakh"], bins=50, log_scale=True, ax=ax[1])
ax[1].set_title("Price (log scale)")
plt.tight_layout()
plt.savefig("docs/eda/01_price_distribution.png", dpi=120)
plt.close()
print("Graph saved")
# Graph 2 and 3: top 10 brands
top = df["brand"].value_counts().head(10).index
t = df[df["brand"].isin(top)]

fig, ax = plt.subplots(1, 2, figsize=(14, 5))
sns.countplot(data=t, y="brand", order=top, ax=ax[0])
ax[0].set_title("Most listed brands")
sns.barplot(data=t, y="brand", x="price_lakh", order=top,
            estimator="median", errorbar=None, ax=ax[1])
ax[1].set_title("Median price (lakh PKR)")
plt.tight_layout()
plt.savefig("docs/eda/02_brands.png", dpi=120)
plt.close()
print("Brands graph saved")
# Graph 3: year, mileage, engine, correlation
df["car_age"] = 2026 - df["year"]
fig, ax = plt.subplots(2, 2, figsize=(13, 9))

y = df[df["year"] >= 1995].groupby("year")["price_lakh"].median()
sns.lineplot(x=y.index, y=y.values, marker="o", ax=ax[0, 0])
ax[0, 0].set_title("Median price by model year")

sns.scatterplot(data=df, x="mileage_km", y="price_lakh", s=8, ax=ax[0, 1])
ax[0, 1].set_yscale("log")
ax[0, 1].set_title("Mileage vs price")

sns.scatterplot(data=df, x="engine_cc", y="price_lakh", s=8, ax=ax[1, 0])
ax[1, 0].set_yscale("log")
ax[1, 0].set_title("Engine size vs price")

cols = ["price_lakh", "car_age", "mileage_km", "engine_cc"]
sns.heatmap(df[cols].corr(), annot=True, cmap="coolwarm",
            vmin=-1, vmax=1, ax=ax[1, 1])
ax[1, 1].set_title("Correlation")

plt.tight_layout()
plt.savefig("docs/eda/03_price_factors.png", dpi=120)
plt.close()
print("Factors graph saved")
# Graph 4: city, fuel, transmission
fig, ax = plt.subplots(1, 3, figsize=(18, 5))

cities = df["city"].value_counts().head(10).index
c = df[df["city"].isin(cities)]
sns.barplot(data=c, y="city", x="price_lakh", order=cities,
            estimator="median", errorbar=None, ax=ax[0])
ax[0].set_title("Median price: top 10 cities")

sns.boxplot(data=df, x="fuel_type", y="price_lakh", ax=ax[1])
ax[1].set_yscale("log")
ax[1].tick_params(axis="x", rotation=45)
ax[1].set_title("Price by fuel type")

sns.boxplot(data=df, x="transmission", y="price_lakh", ax=ax[2])
ax[2].set_yscale("log")
ax[2].set_title("Price by transmission")

plt.tight_layout()
plt.savefig("docs/eda/04_city_fuel_transmission.png", dpi=120)
plt.close()
print("City graph saved")
# Graph 5: top 10 models
models = df["model"].value_counts().head(10).index
m = df[df["model"].isin(models)]

plt.figure(figsize=(9, 5))
sns.barplot(data=m, y="model", x="price_lakh", order=models,
            estimator="median", errorbar=None)
plt.title("Median price: top 10 models (lakh PKR)")
plt.tight_layout()
plt.savefig("docs/eda/05_models.png", dpi=120)
plt.close()
print("Models graph saved")