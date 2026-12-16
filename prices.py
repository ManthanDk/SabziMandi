"""Price history (data.gov.in or the sample CSV), next-day forecast, and the sell-or-wait tip."""
import json
import os
import time
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import pandas as pd

SAMPLE = Path(__file__).with_name("sample_prices.csv")


def load_env(path=Path(__file__).with_name(".env")):
    """NAME=value lines from .env, without overriding what is already set."""
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, found, value = line.partition("=")
            if found and not name.startswith("#"):
                os.environ.setdefault(name.strip(), value.strip().strip("\"'"))


load_env()
# "Variety-wise Daily Market Prices Data of Commodity" (Agmarknet)
API = "https://api.data.gov.in/resource/35985678-0d79-46b4-9ed6-6f13308a1d24"
# "Current Daily Price of Various Commodities from Various Markets": who is reporting now
CURRENT = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"


def to_daily(frame):
    """Modal price per calendar day. Days the mandi was shut are filled in between."""
    by_day = frame.groupby("arrival_date")["modal_price"].median().sort_index()
    return by_day.asfreq("D").interpolate()


def fetch(resource, query):
    with urlopen(f"{resource}?{urlencode(query)}", timeout=15) as response:
        return json.load(response)["records"]


def from_api(commodity, state, district, market, key, today=None):
    query = {"api-key": key, "format": "json", "limit": 500, "sort[Arrival_Date]": "desc", "filters[Commodity]": commodity,
             "filters[State]": state, "filters[District]": district, "filters[Market]": market}
    return parse(fetch(API, query), today or pd.Timestamp.today())


def catalogue_from_api(key):
    """Every (commodity, state, district, mandi) reporting now, read a page at a time."""
    found, offset = set(), 0
    while offset < 100000:  # a page shorter than the limit is not the end: the server may cap it
        records = fetch(CURRENT, {"api-key": key, "format": "json", "limit": 1000, "offset": offset})
        if not records:
            break
        found |= {(r["commodity"], r["state"], r["district"], r["market"]) for r in records}
        offset += len(records)
    if not found:
        raise ValueError("nothing listed")
    return sorted(found)


def parse(records, today):
    frame = pd.DataFrame(records).rename(columns=str.lower)
    frame["arrival_date"] = pd.to_datetime(frame["arrival_date"], dayfirst=True)
    frame["modal_price"] = pd.to_numeric(frame["modal_price"], errors="coerce")
    series = to_daily(frame[frame["modal_price"] > 0])
    series = series[series.index >= today - pd.Timedelta(days=240)]
    if len(series) < 45 or series.index[-1] < today - pd.Timedelta(days=14):
        raise ValueError("not enough recent days")
    return series


down_until = 0.0  # one dead server must not cost 15s on every request


def ask(call, *args):
    """call(*args, key), or None if there is no key or data.gov.in is in trouble."""
    global down_until
    key = os.environ.get("DATA_GOV_IN_API_KEY")
    if not key or time.monotonic() < down_until:
        return None
    try:
        return call(*args, key)
    except Exception as error:  # any API trouble means the sample file, never a crash
        if isinstance(error, (TimeoutError, URLError)):
            down_until = time.monotonic() + 600
        print(f"data.gov.in failed: {type(error).__name__}")  # not the URL: it holds the key
        return None


def catalogue():
    """Returns ((commodity, state, district, mandi) list, True if it came from data.gov.in)."""
    found = ask(catalogue_from_api)
    if found:
        return found, True
    rows = pd.read_csv(SAMPLE)[["commodity", "state", "district", "market"]].drop_duplicates()
    return sorted(rows.itertuples(index=False, name=None)), False


def load(commodity, state, district, market):
    """Returns (daily prices or None if there are none for this mandi, True if they are real)."""
    series = ask(from_api, commodity, state, district, market)
    if series is not None:
        return series, True
    frame = pd.read_csv(SAMPLE, parse_dates=["arrival_date"])
    wanted = (frame["commodity"] == commodity) & (frame["state"] == state) & (frame["district"] == district) & (frame["market"] == market)
    return (to_daily(frame[wanted]), False) if wanted.any() else (None, False)


def features(series):
    """One row per day: what is known that evening, to predict the change by the next day."""
    change = series.diff()
    table = pd.DataFrame({"one": 1.0, "change": change, "before": change.shift(1),
                          "from_week": series - series.rolling(7).mean()})
    for day in range(6):
        table[f"day{day}"] = ((series.index.day_of_week + 1) % 7 == day).astype(float)
    return table


def fit(table, target):
    known = table.notna().all(axis=1) & target.notna()
    return np.linalg.lstsq(table[known].to_numpy(), target[known].to_numpy(), rcond=None)[0]


def forecast(series):
    """Tomorrow's price, plus the average miss over the last 30 days for the model and for 'same as today'."""
    table, target = features(series), series.shift(-1) - series
    train, test = table.iloc[:-31], table.iloc[-31:-1]  # the test days are never used to fit
    truth = target.loc[test.index]
    miss = float(np.abs(test.to_numpy() @ fit(train, target.loc[train.index]) - truth).mean())
    today = float(series.iloc[-1])
    return {"price": today + float(table.iloc[-1].to_numpy() @ fit(table, target)),
            "miss": miss, "naive_miss": float(truth.abs().mean())}


TIPS = {
    "wait": {"hi": "रुकिए — कल भाव बढ़ सकता है, कल बेचिए।", "mr": "थांबा — उद्या भाव वाढू शकतो, उद्या विका."},
    "sell": {"hi": "आज ही बेचिए — कल भाव गिर सकता है।", "mr": "आजच विका — उद्या भाव पडू शकतो."},
    "same": {"hi": "आज बेचिए — कल भाव में खास फ़र्क नहीं दिखता।", "mr": "आज विका — उद्या भावात फारसा फरक दिसत नाही."},
}


def money(per_quintal, quintals):
    return round(per_quintal * quintals)


def advice(today, tomorrow):
    change = (tomorrow - today) / today
    return "wait" if change >= 0.02 else "sell" if change <= -0.02 else "same"
