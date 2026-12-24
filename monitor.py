import json, os
from datetime import datetime, timezone
from pathlib import Path
import requests

URL = "https://api.frankfurter.dev/v1/latest?base=EUR&symbols=INR"
TARGET = 96.0
FILE = Path(__file__).parent / "data/rate_history.json"

def load():
    try:
        return json.loads(FILE.read_text())
    except (OSError, json.JSONDecodeError):
        return {"history": [], "all_time_low": None, "all_time_low_date": None, "below_target": False}

def telegram(message):
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("Telegram secrets not configured; alert logged only:\n" + message)
        return
    resp = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                         json={"chat_id": chat, "text": message}, timeout=20)
    resp.raise_for_status()

def main():
    FILE.parent.mkdir(parents=True, exist_ok=True)
    state = load()
    resp = requests.get(URL, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    date, rate = data["date"], float(data["rates"]["INR"])
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    history = state.get("history", [])
    old_low = state.get("all_time_low")
    new_observation = not history or history[-1]["date"] != date or float(history[-1]["rate"]) != rate
    alerts = []

    if old_low is not None and rate < float(old_low):
        alerts.append(f"📉 New all-time low tracked!\n1 EUR = ₹{rate:.4f}\nPrevious low: ₹{float(old_low):.4f}\nRate date: {date}\n₹100,000 ≈ €{100000/rate:,.2f}")
    below = rate <= TARGET
    if below and not state.get("below_target", False):
        alerts.append(f"🎯 Target reached!\n1 EUR = ₹{rate:.4f} (target ₹{TARGET:.2f})\n₹100,000 ≈ €{100000/rate:,.2f}")

    if new_observation:
        history.append({"date": date, "rate": rate, "checked_at_utc": now})
    if old_low is None or rate < float(old_low):
        state["all_time_low"], state["all_time_low_date"] = rate, date
    state.update(history=history, below_target=below, last_checked_utc=now,
                 latest_rate=rate, latest_rate_date=date)
    FILE.write_text(json.dumps(state, indent=2) + "\n")
    for msg in alerts:
        telegram(msg)
    print(f"{date}: 1 EUR = {rate:.4f} INR; new observation={new_observation}; alerts={len(alerts)}")

if __name__ == "__main__":
    main()
