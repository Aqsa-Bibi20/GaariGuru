from typing import Literal, Optional
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="GaariGuru API")
model = joblib.load("backend/model.joblib")


class Car(BaseModel):
    brand: str
    model: str
    variant: str = "Unknown"
    city: str
    fuel_type: str
    transmission: Literal["Automatic", "Manual"]
    year: int = Field(ge=1961, le=2026)
    mileage_km: Optional[float] = Field(None, ge=0, le=500000)
    engine_cc: Optional[float] = Field(None, ge=600, le=6000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(car: Car):
    row = pd.DataFrame([car.model_dump()]).astype(
        {"mileage_km": float, "engine_cc": float})
    price = model.predict(row)[0]
    return {"predicted_price_pkr": round(float(price)),
            "note": "Estimate of asking price. Car condition is not included."}
import json
import os
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["*"], allow_headers=["*"])

df = pd.read_csv("data/processed/cars_clean.csv")


def filtered(brand: Optional[str] = None, model: Optional[str] = None,
             city: Optional[str] = None, year: Optional[int] = None,
             fuel_type: Optional[str] = None, transmission: Optional[str] = None):
    d = df
    chosen = {"brand": brand, "model": model, "city": city, "year": year,
              "fuel_type": fuel_type, "transmission": transmission}
    for col, value in chosen.items():
        if value:
            d = d[d[col] == value]
    return d


@app.get("/summary")
def summary(d=Depends(filtered)):
    empty = d.empty
    return {"total_ads": len(d),
            "average_price": None if empty else round(float(d["price_pkr"].mean())),
            "median_price": None if empty else round(float(d["price_pkr"].median())),
            "brands": int(d["brand"].nunique()),
            "cities": int(d["city"].nunique())}


@app.get("/options")
def options():
    cols = ["brand", "model", "city", "year", "fuel_type", "transmission"]
    return {c: sorted(df[c].dropna().unique().tolist()) for c in cols}


@app.get("/charts/{group}")
def chart(group: Literal["brand", "year", "city"], d=Depends(filtered)):
    g = d.groupby(group)["price_pkr"].agg(["median", "count"]).reset_index()
    if group == "year":
        g = g.sort_values("year")
    else:
        g = g.sort_values("count", ascending=False).head(10)
    return json.loads(g.to_json(orient="records"))


@app.get("/cars")
def cars(search: str = "",
         sort_by: Literal["price_pkr", "year", "mileage_km"] = "price_pkr",
         order: Literal["asc", "desc"] = "desc",
         page: int = 1, d=Depends(filtered)):
    if search:
        d = d[d["title"].str.contains(search, case=False, regex=False)]
    d = d.sort_values(sort_by, ascending=order == "asc")
    start = (max(page, 1) - 1) * 20
    cols = ["title", "brand", "model", "year", "price_pkr", "mileage_km", "city"]
    rows = json.loads(d[cols].iloc[start:start + 20].to_json(orient="records"))
    return {"total": len(d), "rows": rows}