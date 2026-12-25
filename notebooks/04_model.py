import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

df = pd.read_csv("data/processed/cars_clean.csv")
df = df.drop_duplicates(subset=df.columns.drop(["listing_id", "link"]))

cat = ["brand", "model", "variant", "city", "fuel_type", "transmission"]
num = ["year", "mileage_km", "engine_cc"]
X = df[cat + num]
y = df["price_pkr"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
print("Train:", len(X_train), "Test:", len(X_test))

prep = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist",
                          min_frequency=5, sparse_output=False), cat),
    ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                          StandardScaler()), num),
])

models = {"Median baseline": DummyRegressor(strategy="median"),
          "Linear Regression": LinearRegression()}

for name, model in models.items():
    pipe = make_pipeline(prep, model)
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    print(name)
    print("  MAE (lakh):", round(mean_absolute_error(y_test, pred) / 100000, 2))
    print("  RMSE (lakh):", round(root_mean_squared_error(y_test, pred) / 100000, 2))
    print("  R2:", round(r2_score(y_test, pred), 3))
    from sklearn.ensemble import RandomForestRegressor

rf = make_pipeline(prep, RandomForestRegressor(
    n_estimators=200, min_samples_leaf=2, random_state=42, n_jobs=-1))
rf.fit(X_train, y_train)

for label, data, actual in [("Train", X_train, y_train), ("Test", X_test, y_test)]:
    pred = rf.predict(data)
    print("Random Forest", label)
    print("  MAE (lakh):", round(mean_absolute_error(actual, pred) / 100000, 2))
    print("  RMSE (lakh):", round(root_mean_squared_error(actual, pred) / 100000, 2))
    print("  R2:", round(r2_score(actual, pred), 3))
    import os
import joblib
import numpy as np

pred = rf.predict(X_test)
res = X_test[["brand", "model", "year"]].copy()
res["actual"] = y_test / 100000
res["predicted"] = pred / 100000
res["error"] = (res["actual"] - res["predicted"]).abs()
res["error_pct"] = res["error"] / res["actual"] * 100

res["range"] = pd.cut(res["actual"], [0, 20, 50, 100, np.inf],
                      labels=["0-20", "20-50", "50-100", "100+"])
print(res.groupby("range", observed=True)[["error", "error_pct"]].median().round(1))
print(res.sort_values("error", ascending=False).head(5).round(1).to_string())

same = df.duplicated(subset=cat + num + ["price_pkr"]).sum()
print("Very similar ads:", same)

joblib.dump(rf, "backend/model.joblib", compress=3)
print("Model MB:", round(os.path.getsize("backend/model.joblib") / 1e6, 1))
print("Within 10% of actual:", round((res["error_pct"] <= 10).mean() * 100, 1), "%")