import pandas as pd

import os

import prices
import style
from photos import PHOTOS

os.environ.pop("DATA_GOV_IN_API_KEY", None)  # tests never touch the network

days = pd.date_range("2026-01-01", periods=120)
flat = pd.Series(2000.0, index=days)
assert abs(prices.forecast(flat)["price"] - 2000) < 1
rising = pd.Series([1000.0 + 10 * i for i in range(120)], index=days)
assert abs(prices.forecast(rising)["price"] - 2200) < 5

assert prices.advice(1000, 1030) == "wait"
assert prices.advice(1000, 970) == "sell"
assert prices.advice(1000, 1005) == "same"

records = [{"Arrival_Date": f"{d:%d/%m/%Y}", "Modal_Price": "1500"} for d in days if d.day_of_week != 6]
parsed = prices.parse(records, days[-1])
assert len(parsed) == 120 and parsed.iloc[-1] == 1500  # closed Sundays are filled in
for bad in (records[:10], []):
    try:
        prices.parse(bad, days[-1])
        raise AssertionError("thin data must be refused")
    except (ValueError, KeyError):
        pass

for veg in ("Onion", "Tomato", "Potato", "Cauliflower", "Brinjal"):
    for market in ("Lasalgaon", "Pune", "Nashik", "Azadpur"):
        series, live = prices.load(veg, market)
        result = prices.forecast(series)
        assert not live and len(series) == 240 and 300 < result["price"] < 8000, (veg, market, result)
assert prices.money(1780, 10) == 17800
assert {"hero", "Onion", "Tomato", "Potato", "Cauliflower", "Brinjal"} == set(PHOTOS)
assert all(url.split("/")[2].endswith(".wikimedia.org") and licence for url, _, licence, _ in PHOTOS.values())
assert "gradient" not in style.css(["Onion"])
calls = []


def timeout(*args):
    calls.append(args)
    raise TimeoutError


prices.from_api = timeout
os.environ["DATA_GOV_IN_API_KEY"] = "test"
assert [prices.load("Onion", m)[1] for m in ("Pune", "Nashik")] == [False, False] and len(calls) == 1
print("All checks passed.")
