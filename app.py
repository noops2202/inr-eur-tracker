import json
from pathlib import Path
import pandas as pd
import requests
import streamlit as st

DATA = Path(__file__).parent / "data/rate_history.json"
URL = "https://api.frankfurter.dev/v1/latest?base=EUR&symbols=INR"
TARGET = 98.0
st.set_page_config(page_title="INR → EUR Tracker", page_icon="💶", layout="wide")
st.title("INR → EUR Exchange Rate Tracker")
st.caption("Lower INR per EUR is better when converting rupees into euros.")

def load():
    try:
        return json.loads(DATA.read_text())
    except (OSError, json.JSONDecodeError):
        return {"history": [], "all_time_low": None, "all_time_low_date": None}

state = load()
history = state.get("history", [])
df = pd.DataFrame(history)
try:
    r = requests.get(URL, timeout=15)
    r.raise_for_status()
    live = r.json()
    live_rate, live_date = float(live["rates"]["INR"]), live["date"]
except Exception:
    live_rate, live_date = None, None

if not df.empty:
    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    latest = df.sort_values("date").iloc[-1]
    rate, rate_date = float(latest["rate"]), str(latest["date"])
else:
    rate, rate_date = live_rate, live_date

if rate is None:
    st.error("Could not retrieve an exchange rate. Try again later.")
    st.stop()

low = state.get("all_time_low")
if low is None and not df.empty:
    low = float(df["rate"].min())

amount = st.number_input("Amount to convert (INR)", min_value=1, value=100000, step=1000)
a, b, c = st.columns(3)
a.metric("Latest reference rate", f"₹{rate:,.4f} / €1", help=f"Rate date: {rate_date}")
b.metric("All-time low tracked", f"₹{float(low):,.4f}" if low is not None else "—",
         help=f"Since tracking began. Date: {state.get('all_time_low_date') or '—'}")
c.metric("Euros for your amount", f"€{amount / rate:,.2f}")

st.subheader("Target: ₹98 per €1")
if rate <= TARGET:
    st.success(f"Target reached: ₹{rate:,.4f} per €1.")
else:
    st.info(f"Current rate is ₹{rate-TARGET:,.4f} above your target.")

if not df.empty:
    df = df.dropna(subset=["rate"]).sort_values("date")
    st.subheader("Tracked rate history")
    st.line_chart(df.drop_duplicates("date", keep="last").set_index("date")[["rate"]])
    shown = df.sort_values("date", ascending=False)[["date", "rate"]].copy()
    shown["rate"] = shown["rate"].map(lambda x: f"₹{x:,.4f}")
    st.dataframe(shown, use_container_width=True, hide_index=True)
else:
    st.caption("Historical data will appear after the first scheduled check.")

st.caption("Source: Frankfurter API (ECB reference rates). This is not a live intraday market quote. The workflow checks every 15 minutes, but the source generally publishes new reference rates on working days.")
