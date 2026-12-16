import argparse
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import requests

API = "https://api.census.gov/data/timeseries/eits/mrts"
DB = Path(__file__).resolve().parent / "data" / "retailpulse.db"
CATEGORIES = {
    "442": "Furniture and home furnishings", "443": "Electronics and appliances",
    "446": "Health and personal care", "448": "Clothing and accessories",
    "451": "Sporting goods, hobby, books and music",
    "449": "Furniture, home furnishings, electronics and appliances",
    "456": "Health and personal care (456)", "458": "Clothing and accessories (458)",
    "459": "Sporting goods, hobby, musical instrument, book and miscellaneous",
}
FIELDS = "cell_value,category_code,data_type_code,seasonally_adj,error_data,time_slot_id"


def fetch_year(session, year, key):
    try:
        response = session.get(
            API, params={"get": FIELDS, "time": year, "key": key}, timeout=45
        )
        response.raise_for_status()
    except requests.HTTPError as error:
        raise RuntimeError(f"Census returned HTTP {error.response.status_code} for {year}.") from None
    except requests.RequestException:
        raise RuntimeError(f"Census request failed for {year}.") from None

    try:
        header, *rows = response.json()
        frame = pd.DataFrame(rows, columns=header)
        if not set(FIELDS.split(",") + ["time"]).issubset(frame.columns):
            raise ValueError("Missing fields")
        return frame
    except (ValueError, TypeError):
        raise RuntimeError(f"Census returned an unexpected response for {year}. Check the key.") from None


def clean(raw, start, end):
    sales = raw.loc[
        raw["data_type_code"].str.strip().eq("SM")
        & raw["seasonally_adj"].str.strip().str.lower().eq("no")
        & raw["error_data"].str.strip().str.lower().eq("no"),
        ["category_code", "time", "cell_value"],
    ].copy()
    sales["code"] = sales["category_code"].str.strip()
    sales = sales[sales["code"].isin(CATEGORIES)].copy()
    monthly = sales["time"].str.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", na=False)
    sales["month"] = pd.to_datetime(sales["time"].where(monthly), format="%Y-%m", errors="coerce")
    sales["sales_m"] = pd.to_numeric(sales["cell_value"], errors="coerce")
    valid = sales["month"].dt.year.between(start, end) & sales["sales_m"].gt(0)
    valid &= sales["sales_m"].lt(float("inf"))
    clean_sales = sales.loc[valid, ["code", "month", "sales_m"]].drop_duplicates().copy()
    if clean_sales.duplicated(["code", "month"]).any():
        raise ValueError("Conflicting monthly sales values exist for a category and month.")
    coverage = clean_sales.groupby("code")["month"].nunique()
    complete = set(coverage[coverage.eq(12 * (end - start + 1))].index)
    print("Month coverage by candidate category:", coverage.to_dict())
    print(f"Excluded missing/invalid observations: {(~valid).sum()}")
    print(f"Removed exact duplicates: {valid.sum() - len(clean_sales)}")

    # Select one taxonomy cohort so legacy and successor industries are never compared.
    cohorts = [{"442", "443", "446", "448", "451"}, {"449", "456", "458", "459"}]
    eligible = max((complete & cohort for cohort in cohorts), key=len)
    if len(eligible) < 3:
        raise ValueError("Fewer than three comparable categories have complete coverage. Inspect coverage before changing the year range.")
    result = clean_sales[clean_sales["code"].isin(eligible)].copy()
    result["month"] = result["month"].dt.strftime("%Y-%m-%d")
    return result.sort_values(["code", "month"])


def write_db(sales, retrieved_at, path=DB):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as temporary:
        candidate = Path(temporary) / "retailpulse.db"
        with sqlite3.connect(candidate) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.executescript("""
                CREATE TABLE industries (code TEXT PRIMARY KEY, name TEXT NOT NULL);
                CREATE TABLE sales (
                    code TEXT NOT NULL REFERENCES industries(code),
                    month TEXT NOT NULL,
                    sales_m REAL NOT NULL CHECK (sales_m > 0),
                    PRIMARY KEY (code, month)
                );
                CREATE TABLE snapshot (source TEXT NOT NULL, retrieved_at TEXT NOT NULL);
            """)
            conn.executemany("INSERT INTO industries VALUES (?, ?)",
                             [(code, CATEGORIES[code]) for code in sales["code"].unique()])
            conn.executemany("INSERT INTO sales VALUES (?, ?, ?)",
                             sales[["code", "month", "sales_m"]].itertuples(index=False, name=None))
            conn.execute("INSERT INTO snapshot VALUES (?, ?)", (API, retrieved_at))
        candidate.replace(path)


def build(start=2017, end=2025, path=DB, key=None):
    key = (key or os.environ.get("CENSUS_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set CENSUS_API_KEY before collecting data.")
    if end - start < 1:
        raise ValueError("Select at least two complete calendar years.")
    with requests.Session() as session:
        raw = pd.concat([fetch_year(session, year, key) for year in range(start, end + 1)],
                        ignore_index=True)
    sales = clean(raw, start, end)
    write_db(sales, datetime.now(timezone.utc).isoformat(), path)
    print(f"Saved {len(sales):,} observations across {sales['code'].nunique()} categories.")
    return sales


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the RetailPulse SQLite snapshot.")
    parser.add_argument("--start", type=int, default=2017)
    parser.add_argument("--end", type=int, default=2025)
    args = parser.parse_args()
    build(args.start, args.end)
