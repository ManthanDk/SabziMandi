from datetime import datetime, timedelta, timezone
from html import escape
from urllib.parse import quote

import altair as alt
import pandas as pd
import streamlit as st

import prices
import style
from photos import PHOTOS

st.set_page_config(page_title="SabziMandi: sell today or wait?", page_icon="🧅", layout="wide")

# Vegetables we have Hindi and Marathi names for. Keys are spelt as data.gov.in spells them.
VEGETABLES = {"Onion": ("प्याज़", "कांदा"), "Tomato": ("टमाटर", "टोमॅटो"), "Potato": ("आलू", "बटाटा"), "Brinjal": ("बैंगन", "वांगी"),
              "Cabbage": ("पत्ता गोभी", "कोबी"), "Cauliflower": ("फूलगोभी", "फ्लॉवर"),
              "Bhindi(Ladies Finger)": ("भिंडी", "भेंडी"), "Green Chilli": ("हरी मिर्च", "हिरवी मिरची"), "Methi(Leaves)": ("मेथी", "मेथी")}
WORDS = {
    "hi": {"hello": ("सुप्रभात", "नमस्ते", "शुभ संध्या", "शुभ रात्रि"), "ask": "आज बेचें या कल?", "today": "आज का भाव", "next": "कल का अनुमान",
           "how": "कितना माल बेचना है? (क्विंटल)", "slip": "मंडी पर्ची", "sell_today": "आज बेचें तो", "sell_next": "कल बेचें तो (अनुमान)",
           "more": "रुकने पर ज़्यादा", "less": "रुकने पर कम", "spoil": "माल खराब होना और भाड़ा इसमें शामिल नहीं।", "sample": "नमूना भाव, असली नहीं", "send": "WhatsApp पर भेजें", "chart": "पिछले 60 दिन",
           "veg": "सब्ज़ी", "state": "राज्य", "district": "ज़िला", "mandi": "मंडी", "none": "इस मंडी में इसके भाव अभी उपलब्ध नहीं हैं। दूसरा चुनें।"},
    "mr": {"hello": ("शुभ सकाळ", "नमस्कार", "शुभ संध्याकाळ", "शुभ रात्री"), "ask": "आज विकावे की उद्या?", "today": "आजचा भाव", "next": "उद्याचा अंदाज",
           "how": "किती माल विकायचा आहे? (क्विंटल)", "slip": "मंडी पावती", "sell_today": "आज विकल्यास", "sell_next": "उद्या विकल्यास (अंदाज)",
           "more": "थांबल्यास जास्त", "less": "थांबल्यास कमी", "spoil": "माल खराब होणे आणि भाडे यात धरलेले नाही.", "sample": "नमुना भाव, खरे नाहीत", "send": "WhatsApp वर पाठवा", "chart": "मागील ६० दिवस",
           "veg": "भाजी", "state": "राज्य", "district": "जिल्हा", "mandi": "बाजार समिती", "none": "या बाजारात याचे भाव सध्या उपलब्ध नाहीत. दुसरा पर्याय निवडा."},
}


@st.cache_data(ttl=3600)
def catalogue():
    return prices.catalogue()


@st.cache_data(ttl=600)
def look_up(commodity, state, district, mandi):
    series, live = prices.load(commodity, state, district, mandi)
    return series, live, None if series is None else prices.forecast(series)


def pick(column, label, options, key, preferred, **kwargs):
    """A searchable dropdown that keeps the choice when the list around it changes."""
    if st.session_state.get(key) not in options:
        st.session_state[key] = preferred if preferred in options else options[0]
    return column.selectbox(label, options, key=key, **kwargs)


def way(today, tomorrow):
    """Arrow and colour class: red for a rise, green for a fall."""
    return ("▲", "up") if tomorrow >= today else ("▼", "down")


st.html(style.css())
top = st.container()  # hero and ticker need the choices below
language = st.segmented_control("Language", ["hi", "mr"], default="hi", required=True, key="lang", label_visibility="collapsed",
                                format_func={"hi": "हिन्दी", "mr": "मराठी"}.get)
words, name = WORDS[language], 0 if language == "hi" else 1


def called(commodity):
    """Its Hindi or Marathi name if we know it, else data.gov.in's own."""
    return VEGETABLES[commodity][name] if commodity in VEGETABLES else commodity


def option(commodity):
    """Both names, so typing "methi" finds मेथी."""
    english = "Okra, " + commodity if commodity.startswith("Bhindi") else commodity
    return f"{VEGETABLES[commodity][name]} · {english}" if commodity in VEGETABLES else english


listed = catalogue()[0]
vegetable = pick(st, words["veg"], sorted({row[0] for row in listed}), "veg", "Onion", format_func=option)
places = [row[1:] for row in listed if row[0] == vegetable]
first, second, third = st.columns(3)
state = pick(first, words["state"], sorted({p[0] for p in places}), "state", "Maharashtra")
district = pick(second, words["district"], sorted({p[1] for p in places if p[0] == state}), "district", "Nashik")
market = pick(third, words["mandi"], sorted({p[2] for p in places if p[:2] == (state, district)}), "market", "Nashik")

series, live, result = look_up(vegetable, state, district, market)

hour = datetime.now(timezone(timedelta(hours=5, minutes=30))).hour
part = 3 if hour < 5 or hour >= 20 else 0 if hour < 12 else 1 if hour < 17 else 2
ticks = ""
traded = {row[0] for row in listed if row[1:] == (state, district, market)}
for veg in VEGETABLES:
    if veg not in traded:
        continue
    s, _, r = look_up(veg, state, district, market)
    if s is None:
        continue
    arrow, tone = way(s.iloc[-1], r["price"])
    ticks += f'<span>{called(veg)} ₹{s.iloc[-1] / 100:.2f} <em class="{tone}">{arrow} {abs(r["price"] / s.iloc[-1] - 1):.1%}</em></span>'
ticker = f'<div class="ticker" aria-label="Prices at {escape(market)}"><div>{ticks}</div><div aria-hidden="true">{ticks}</div></div>' if ticks else ""
top.html(f"""<div class="hero"><div class="photo"><img src="{PHOTOS['hero'][0]}" alt="A vegetable seller with baskets of tomatoes and gourds"
    style="filter: brightness({(1, 1, .92, .8)[part]})"></div>
  <div class="plate" lang="{language}"><h1>Sabzi<b>Mandi</b></h1><p>{words['hello'][part]} · {words['ask']}</p></div></div>
{ticker}""")

if series is None:
    st.info(words["none"])
    st.stop()
today, tomorrow = float(series.iloc[-1]), result["price"]
last_day, next_day = series.index[-1], series.index[-1] + pd.Timedelta(days=1)

if not live:
    st.warning("Sample prices, made up for this demo. Do not sell or buy on them.", icon="⚠️")

verdict = prices.advice(today, tomorrow)
arrow, tone = way(today, tomorrow)
move, miss = tomorrow - today, result["miss"]
note = f"Last 30 days the forecast missed by ₹{miss / 100:.2f}/kg on average; guessing “same as today” missed by ₹{result['naive_miss'] / 100:.2f}."
if miss >= result["naive_miss"]:
    note += " Here the forecast is no better than that guess, so give the tip little weight."
if verdict != "same" and abs(move) < miss:
    note += " This move is smaller than the usual miss, so it could easily go the other way."

st.html("""<div class="guess" role="note">
<p lang="en">This is only a guess based on government mandi price data. Prices can change. Check your local mandi before you sell.</p>
<p lang="hi">यह सरकारी मंडी भाव के आँकड़ों पर आधारित सिर्फ़ एक अनुमान है। भाव बदल सकते हैं। बेचने से पहले अपनी स्थानीय मंडी में भाव पता करें।</p>
<p lang="mr">हा सरकारी बाजारभावाच्या आकडेवारीवर आधारित फक्त एक अंदाज आहे. भाव बदलू शकतात. विकण्यापूर्वी तुमच्या स्थानिक बाजार समितीत भाव तपासा.</p>
</div>""")

photo = f'<img src="{PHOTOS[vegetable][0]}" alt="">' if vegetable in PHOTOS else ""
left, right = st.columns(2, gap="medium")
with left:
    st.html(f"""<div class="answer"><div class="tip {verdict}" lang="{language}">{photo}{prices.TIPS[verdict][language]}</div>
      <div class="rates"><div>{words['today']}<b>₹{today / 100:.2f}</b>{last_day:%d %b} · kg</div>
        <span class="arrow {tone}">{arrow}</span>
        <div>{words['next']}<b class="{tone}">₹{tomorrow / 100:.2f}</b>{next_day:%d %b} · {move / today:+.1%}</div></div>
      <p class="note">{note}</p></div>""")
    quintals = st.number_input(words["how"], min_value=1, max_value=1000, value=10, step=1)
    now, later = prices.money(today, quintals), prices.money(tomorrow, quintals)
    gain = later - now
    st.html(f"""<div class="slip" lang="{language}">
      <header><span>{words['slip']}</span><span>{escape(called(vegetable))} · {escape(market)} · {quintals} qtl</span></header>
      <div class="row"><span>{words['sell_today']}</span><b>₹{now:,}</b></div>
      <div class="row"><span>{words['sell_next']}</span><b>₹{later:,}</b></div>
      <div class="row diff {'up' if gain >= 0 else 'down'}"><span>{words['more' if gain >= 0 else 'less']}</span><b>{'+' if gain >= 0 else '−'}₹{abs(gain):,}</b></div>
      <small>{words['spoil']}{'' if live else ' · ' + words['sample']}</small></div>""")

with right:
    st.subheader(words["chart"])
    colour = style.TOMATO if tomorrow >= today else style.LEAF
    history = (series.iloc[-60:] / 100).rename("price").rename_axis("date").reset_index()
    ahead = pd.DataFrame({"date": [last_day, next_day], "price": [today / 100, tomorrow / 100]})
    x = alt.X("date:T", title=None, axis=alt.Axis(format="%d %b", tickCount=5, labelOverlap=True, grid=False))
    y = alt.Y("price:Q", title="₹/kg", scale=alt.Scale(zero=False, nice=True))
    tips = [alt.Tooltip("date:T", format="%d %b"), alt.Tooltip("price:Q", format=".2f", title="₹/kg")]
    chart = (alt.Chart(history).mark_line(color=style.JUTE, strokeWidth=3).encode(x=x, y=y, tooltip=tips)
             + alt.Chart(ahead).mark_line(color=colour, strokeWidth=4).encode(x=x, y=y)
             + alt.Chart(ahead.iloc[[1]]).mark_point(color=colour, fill=colour, size=170).encode(x=x, y=y, tooltip=tips))
    st.altair_chart(chart.properties(height=280, background=style.PAPER, padding={"left": 12, "right": 16, "top": 12, "bottom": 12}), width="stretch", theme=None)

    message = (f"SabziMandi: {called(vegetable)}, {market}\n{words['sell_today']}: ₹{today / 100:.2f}/kg\n"
               f"{words['sell_next']}: ₹{tomorrow / 100:.2f}/kg\n{prices.TIPS[verdict][language]}" + ("" if live else f"\n({words['sample']})"))
    st.link_button(words["send"], "https://wa.me/?text=" + quote(message), width="stretch")

credits = " · ".join(f'<a href="{page}" target="_blank">{author} ({licence})</a>' for _, author, licence, page in PHOTOS.values())
st.html(f'<p class="credits">{"Data: Agmarknet via data.gov.in." if live else "Data: made-up sample file."} Photos, Wikimedia Commons: {credits}</p>')
