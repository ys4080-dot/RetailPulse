import sqlite3
from contextlib import closing

import pandas as pd

from pipeline import DB


def catalog(path=DB):
    if not path.is_file():
        raise FileNotFoundError("Build the Census snapshot with pipeline.py before starting Dash.")
    with closing(sqlite3.connect(path)) as conn:
        industries = conn.execute("SELECT code, name FROM industries ORDER BY name").fetchall()
        first, last = conn.execute("SELECT MIN(month), MAX(month) FROM sales").fetchone()
        captured = conn.execute("SELECT retrieved_at FROM snapshot").fetchone()[0]
    return industries, int(first[:4]), int(last[:4]), captured


def query_sales(codes, first, last, path=DB):
    placeholders = ", ".join("?" for _ in codes)
    query = f"""
        SELECT s.month, s.sales_m, i.name AS industry
        FROM sales AS s JOIN industries AS i ON s.code = i.code
        WHERE s.code IN ({placeholders}) AND s.month BETWEEN ? AND ?
        ORDER BY s.month, i.name
    """
    with closing(sqlite3.connect(path)) as conn:
        return pd.read_sql_query(query, conn, params=[*codes, f"{first}-01-01", f"{last}-12-01"],
                                 parse_dates=["month"])


def calculate(monthly):
    data = monthly.assign(year=monthly["month"].dt.year,
                          month_number=monthly["month"].dt.month,
                          sales_b=monthly["sales_m"] / 1000)
    keys = ["industry", "year"]
    complete = data.groupby(keys)["month_number"].transform("nunique").eq(12)
    data = data[complete].copy()
    data["index"] = 100 * data["sales_b"] / data.groupby(keys)["sales_b"].transform("mean")
    annual = data.groupby(keys)["sales_b"].sum().rename("sales_b").reset_index()
    prior = annual.assign(year=annual["year"] + 1).rename(columns={"sales_b": "prior_b"})
    annual = annual.merge(prior, on=keys, how="left")
    annual["growth"] = 100 * (annual["sales_b"] / annual["prior_b"] - 1)
    holiday = (data.assign(holiday=data["month_number"].ge(11))
               .groupby(keys + ["holiday"])["sales_b"].mean().unstack())
    holiday["uplift"] = 100 * (holiday[True] / holiday[False] - 1)
    summary = annual[annual["year"].eq(annual["year"].max())].merge(
        holiday.groupby(level="industry")["uplift"].median(), on="industry"
    )
    heat = data.pivot_table(index="industry", columns="month_number", values="index", aggfunc="median")
    return data, summary, heat
