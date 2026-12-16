# SabziMandi

**Sell today, or wait until tomorrow?** SabziMandi predicts tomorrow's vegetable price at an Indian mandi and answers with one line in Hindi or Marathi.

![SabziMandi on a desktop screen](docs/desktop.png)

| Phone, Hindi | Phone, Marathi |
| --- | --- |
| <img src="docs/phone.png" width="300" alt="SabziMandi on a phone, tip in Hindi"> | <img src="docs/phone-marathi.png" width="300" alt="SabziMandi on a phone, tip in Marathi"> |

## What it does

- Searchable dropdowns for vegetable, state, district and mandi: type "methi" and the list filters. Only the picked mandi's prices are shown.
- The sample has nine vegetables. With real data, the dropdowns are filled from what data.gov.in returns.
- A moving price strip for the common vegetables at the picked mandi: red when the forecast goes up, green when it goes down.
- Today's modal price and tomorrow's forecast, in rupees per kg.
- A tip: **wait** if the forecast rises 2% or more, **sell today** if it falls 2% or more, otherwise sell today because little changes.
- A 60-day price chart.
- A mandi parchi (slip): enter how many quintals you have and see the money today, tomorrow, and the difference.
- A note in English, Hindi and Marathi that the forecast is only a guess.
- Send the result to WhatsApp.

## Run it

```
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

## Data

Without a key the app uses `sample_prices.csv`, which is **made up** (see `make_sample.py`) and is labelled on screen. Do not make selling decisions from it.

For real Agmarknet prices, get a free API key from [data.gov.in](https://data.gov.in) and set it before starting:

Put it in a file named `.env` next to `app.py`, which git ignores:

```
DATA_GOV_IN_API_KEY=your-key
```

If the API is down, the app falls back to the sample and says so. If a mandi has too few recent days and is not in the sample, it says prices are not available. No real records have come through yet, so the live path is untested against real data.

## The forecast

A linear regression, fitted separately for each vegetable and mandi, predicts the change to the next day from:

| Input | Meaning |
| --- | --- |
| Today's change | Moves often carry on for a day or two |
| Yesterday's change | The same, one day older |
| Distance from the 7-day average | Unusually high or low prices tend to drift back |
| Day of the week | Some market days are busier than others |

It does not know about weather, arrivals, festivals or policy, so treat the tip as one input, not advice to rely on.

## Check

```
python test_mandi.py
```

## Photos

The photos load from Wikimedia Commons, so they need an internet connection. Each author and licence is listed in `photos.py` and at the bottom of the app.

## Credit

I chose the idea, features, stack and look, and used AI (Claude) as a coding assistant along the way.
