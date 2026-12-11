"""Receives Alertmanager webhooks and forwards them to Telegram.

The Telegram Bot API is plain HTTPS, so an optional HTTP/SOCKS proxy is
supported via TELEGRAM_PROXY (MTProto proxies do not work for it).
"""

import logging
import os

import requests
from flask import Flask, request

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
PROXY = os.environ.get("TELEGRAM_PROXY", "")
PORT = int(os.environ.get("BRIDGE_PORT", "8080"))
MAX_MESSAGE_LEN = 4096

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("telegram-bridge")


def format_alert(alert):
    status = alert.get("status", "firing")
    labels = alert.get("labels", {})
    annotations = alert.get("annotations", {})
    icon = "🔥" if status == "firing" else "✅"
    name = labels.get("alertname", "alert")
    severity = labels.get("severity", "")
    lines = [f"{icon} {name}" + (f" [{severity}]" if severity else "")]
    for key in ("summary", "description"):
        if annotations.get(key):
            lines.append(annotations[key])
    text = "\n".join(lines)
    if len(text) > MAX_MESSAGE_LEN:
        text = text[: MAX_MESSAGE_LEN - 1] + "…"
    return text


def send_telegram(text):
    if not BOT_TOKEN or not CHAT_ID:
        log.warning("Telegram is not configured, dropping message: %s", text)
        return False
    proxies = {"http": PROXY, "https": PROXY} if PROXY else None
    response = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text, "disable_web_page_preview": "true"},
        proxies=proxies,
        timeout=15,
    )
    response.raise_for_status()
    return True


@app.post("/alert")
def alert():
    payload = request.get_json(silent=True) or {}
    for item in payload.get("alerts", []):
        text = format_alert(item)
        log.info("alert: %s", text.replace("\n", " | "))
        try:
            send_telegram(text)
        except Exception as exc:  # noqa: BLE001 - a bad alert must not crash the bridge
            log.error("failed to send to Telegram: %s", exc)
    return "", 200


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
