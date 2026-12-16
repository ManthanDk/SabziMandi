"""Writes sample_prices.csv: made-up but plausible mandi prices, used when data.gov.in is not available."""
import numpy as np
import pandas as pd

VEGETABLES = {"Onion": 1800, "Tomato": 2200, "Potato": 1400, "Cauliflower": 1600, "Brinjal": 2600,
              "Cabbage": 1200, "Bhindi(Ladies Finger)": 3200, "Green Chilli": 4000, "Methi(Leaves)": 2000}  # names as data.gov.in spells them  # rupees per quintal
# (state, district, mandi, price level). The second group has its own random seed, so adding to it leaves the first alone.
FIRST = [("Maharashtra", "Nashik", "Lasalgaon", 0.92), ("Maharashtra", "Pune", "Pune", 1.05),
         ("Maharashtra", "Nashik", "Nashik", 1.0), ("NCT of Delhi", "Delhi", "Azadpur", 1.12)]
MORE = [("Maharashtra", "Nagpur", "Nagpur", 1.03), ("Maharashtra", "Wardha", "Wardha", 0.97),
        ("Maharashtra", "Wardha", "Hinganghat", 0.95), ("Maharashtra", "Nashik", "Pimpalgaon", 0.93),
        ("Maharashtra", "Solapur", "Solapur", 0.96), ("Maharashtra", "Kolhapur", "Kolhapur", 1.06),
        ("Maharashtra", "Ahmednagar", "Ahmednagar", 0.95), ("Maharashtra", "Chhatrapati Sambhajinagar", "Chhatrapati Sambhajinagar", 0.99),
        ("Maharashtra", "Amravati", "Amravati", 1.01), ("Maharashtra", "Jalgaon", "Jalgaon", 0.94),
        ("Maharashtra", "Sangli", "Sangli", 1.02), ("Madhya Pradesh", "Indore", "Indore", 0.9),
        ("Karnataka", "Bengaluru", "Bengaluru", 1.15)]

days = pd.date_range(end="2026-12-16", periods=240)
rows = []
for seed, markets in ((7, FIRST), (11, MORE)):
    rng = np.random.default_rng(seed)
    for veg, base in VEGETABLES.items():
        for state, district, market, factor in markets:
            level, move = base * factor, 0.0
            for day in days:
                move = 0.45 * move + rng.normal(0, 0.028)  # moves carry over a little, as arrivals do
                level += level * move + 0.04 * (base * factor - level)
                weekly = 1.03 if day.day_of_week == 0 else 0.98 if day.day_of_week == 5 else 1.0
                rows.append((day.date(), state, district, market, veg, round(level * weekly, -1)))
frame = pd.DataFrame(rows, columns=["arrival_date", "state", "district", "market", "commodity", "modal_price"])
# one mandi with a sharp dip and first recovery, so the sample shows a "wait" day too
tail = frame.index[(frame["market"] == "Nashik") & (frame["commodity"] == "Onion")][-5:]
frame.loc[tail, "modal_price"] = (frame.loc[tail, "modal_price"] * [1, 1, 0.92, 0.82, 0.86]).round(-1)
frame.to_csv("sample_prices.csv", index=False)
