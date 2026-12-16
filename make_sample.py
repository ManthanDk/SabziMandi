"""Writes sample_prices.csv: made-up but plausible mandi prices, used when data.gov.in is not available."""
import numpy as np
import pandas as pd

VEGETABLES = {"Onion": 1800, "Tomato": 2200, "Potato": 1400, "Cauliflower": 1600, "Brinjal": 2600}  # rupees per quintal
MARKETS = {"Lasalgaon": 0.92, "Pune": 1.05, "Nashik": 1.0, "Azadpur": 1.12}

rng = np.random.default_rng(7)
days = pd.date_range(end="2026-12-16", periods=240)
rows = []
for veg, base in VEGETABLES.items():
    for market, factor in MARKETS.items():
        level, move = base * factor, 0.0
        for day in days:
            move = 0.45 * move + rng.normal(0, 0.028)  # moves carry over a little, as arrivals do
            level += level * move + 0.04 * (base * factor - level)
            weekly = 1.03 if day.day_of_week == 0 else 0.98 if day.day_of_week == 5 else 1.0
            rows.append((day.date(), market, veg, round(level * weekly, -1)))
frame = pd.DataFrame(rows, columns=["arrival_date", "market", "commodity", "modal_price"])
# one mandi with a sharp dip and first recovery, so the sample shows a "wait" day too
tail = frame.index[(frame["market"] == "Nashik") & (frame["commodity"] == "Onion")][-5:]
frame.loc[tail, "modal_price"] = (frame.loc[tail, "modal_price"] * [1, 1, 0.92, 0.82, 0.86]).round(-1)
frame.to_csv("sample_prices.csv", index=False)
