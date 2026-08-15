from flask import Flask, request
import requests
import os
import hmac
import hashlib
import base64

app = Flask(__name__)

CHANNEL_ACCESS_TOKEN = os.getenv("CHANNEL_ACCESS_TOKEN")
CHANNEL_SECRET = os.getenv("CHANNEL_SECRET")


@app.route("/")
def home():
    return "LINE Bot is running!"


@app.route("/callback", methods=["POST"])
def callback():
    body = request.get_data(as_text=True)
    signature = request.headers.get("X-Line-Signature", "")

    hash_value = hmac.new(
        CHANNEL_SECRET.encode("utf-8"),
        body.encode("utf-8"),
        hashlib.sha256
    ).digest()

    expected_signature = base64.b64encode(hash_value).decode("utf-8")

    if not hmac.compare_digest(signature, expected_signature):
        return "Invalid signature", 400

    data = request.json

    for event in data.get("events", []):
        if event.get("type") == "message":
            reply_token = event["replyToken"]

            headers = {
                "Authorization": f"Bearer {CHANNEL_ACCESS_TOKEN}",
                "Content-Type": "application/json"
            }

            message = {
                "replyToken": reply_token,
                "messages": [
                    {
                        "type": "text",
                        "text": "Xin chào! 👋"
                    }
                ]
            }

            requests.post(
                "https://api.line.me/v2/bot/message/reply",
                headers=headers,
                json=message
            )

    return "OK", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)