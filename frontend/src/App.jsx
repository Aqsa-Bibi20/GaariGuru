import { useEffect, useState } from "react";
import {
  ResponsiveContainer, BarChart, Bar, LineChart, Line,
  XAxis, YAxis, Tooltip, CartesianGrid,
} from "recharts";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const FILTERS = [
  ["brand", "Brand"], ["model", "Model"], ["year", "Year"],
  ["city", "City"], ["fuel_type", "Fuel"], ["transmission", "Transmission"],
];

const lakh = (v) => (v == null ? "–" : `${(v / 100000).toFixed(1)} lakh`);

async function get(path) {
  const res = await fetch(API + path);
  if (!res.ok) throw new Error("Request failed");
  return res.json();
}

function Card({ title, note, children }) {
  return (
    <section className="card">
      <h2>{title}</h2>
      {children}
      <p className="note">{note}</p>
    </section>
  );
}

// Plain-language finding, worked out from the data on screen
function finding(rows, key) {
  if (!rows.length) return "No ads match these filters.";
  const top = rows.reduce((a, b) => (b.median > a.median ? b : a));
  return `${top[key]} has the highest median asking price here: ${lakh(top.median)} (${top.count} ads).`;
}

function PriceBars({ rows, name, color }) {
  return (
    <ResponsiveContainer width="100%" height={320}>
      <BarChart data={rows} layout="vertical" margin={{ left: 20 }}>
        <CartesianGrid strokeDasharray="3 3" horizontal={false} />
        <XAxis type="number" tickFormatter={(v) => v / 100000} />
        <YAxis type="category" dataKey={name} width={90} />
        <Tooltip formatter={(v) => [lakh(v), "Median price"]} />
        <Bar dataKey="median" fill={color} radius={[0, 6, 6, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export default function App() {
  const [options, setOptions] = useState({});
  const [filters, setFilters] = useState({});
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    get("/options").then(setOptions).catch(() => setError("Cannot reach the API."));
  }, []);

  useEffect(() => {
    let current = true; // ignore old replies if filters change quickly
    const chosen = Object.entries(filters).filter(([, v]) => v);
    const q = "?" + new URLSearchParams(chosen).toString();
    Promise.all([
      get("/summary" + q), get("/charts/brand" + q),
      get("/charts/year" + q), get("/charts/city" + q),
    ])
      .then(([summary, brand, year, city]) => {
        if (!current) return;
        setData({ summary, brand, year: year.filter((r) => r.year >= 1995), city });
        setError("");
      })
      .catch(() => current && setError("Cannot reach the API. Is the backend running?"));
    return () => { current = false; };
  }, [filters]);

  const s = data?.summary;
  const newest = data?.year.at(-1);

  return (
    <>
      <header>
        <h1>🚗 GaariGuru</h1>
        <p>Used car market intelligence for Pakistan</p>
      </header>

      <main>
        <div className="filters">
          {FILTERS.map(([key, label]) => (
            <label key={key}>
              {label}
              <select
                value={filters[key] || ""}
                onChange={(e) => setFilters({ ...filters, [key]: e.target.value })}
              >
                <option value="">All</option>
                {(options[key] || []).map((o) => <option key={o}>{o}</option>)}
              </select>
            </label>
          ))}
          <button onClick={() => setFilters({})}>Reset</button>
        </div>

        {error && <p className="error">{error}</p>}
        {!data && !error && <p>Loading…</p>}

        {data && (
          <>
            <div className="kpis">
              {[
                ["Total ads", s.total_ads.toLocaleString()],
                ["Average price", lakh(s.average_price)],
                ["Median price", lakh(s.median_price)],
                ["Brands", s.brands],
                ["Cities", s.cities],
              ].map(([label, value]) => (
                <div className="kpi" key={label}>
                  <span>{label}</span>
                  <strong>{value}</strong>
                </div>
              ))}
            </div>

            <div className="grid">
              <Card title="Price by brand (most listed)" note={finding(data.brand, "brand")}>
                <PriceBars rows={data.brand} name="brand" color="#0d9488" />
              </Card>
              <Card title="Price by city (most listed)" note={finding(data.city, "city")}>
                <PriceBars rows={data.city} name="city" color="#f59e0b" />
              </Card>
            </div>

            <Card
              title="Median price by model year (1995 onwards)"
              note={newest ? `Model year ${newest.year}: median ${lakh(newest.median)}.` : "No ads match these filters."}
            >
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={data.year}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="year" />
                  <YAxis tickFormatter={(v) => v / 100000} />
                  <Tooltip formatter={(v) => [lakh(v), "Median price"]} />
                  <Line dataKey="median" stroke="#4f46e5" strokeWidth={3} />
                </LineChart>
              </ResponsiveContainer>
            </Card>

            <p className="note">
              Chart values are in lakh PKR. These are asking prices from PakWheels ads
              collected on 28 September 2026, not final sale prices.
            </p>
          </>
        )}
      </main>
    </>
  );
}
