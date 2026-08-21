from flask import Flask, request
import requests
import os
import hmac
import hashlib
import base64
import threading

app = Flask(__name__)

CHANNEL_SECRET = os.getenv("CHANNEL_SECRET")
APPS_SCRIPT_URL = os.getenv("APPS_SCRIPT_URL")


@app.route("/")
def home():
    return "LINE Bot is running!"


def forward_to_apps_script(body):
    try:
        response = requests.post(
            APPS_SCRIPT_URL,
            data=body,
            headers={
                "Content-Type": "application/json"
            },
            timeout=60
        )

        print("Apps Script status:", response.status_code)

    except Exception as e:
        print("Apps Script error:", str(e))


@app.route("/callback", methods=["POST"])
def callback():
    body = request.get_data()
    signature = request.headers.get("X-Line-Signature", "")

    # Kiểm tra chữ ký từ LINE
    if not CHANNEL_SECRET:
        return "CHANNEL_SECRET is missing", 500

    hash_value = hmac.new(
        CHANNEL_SECRET.encode("utf-8"),
        body,
        hashlib.sha256
    ).digest()

    expected_signature = base64.b64encode(hash_value).decode("utf-8")

    if not hmac.compare_digest(signature, expected_signature):
        return "Invalid signature", 400

    # Kiểm tra Apps Script URL
    if not APPS_SCRIPT_URL:
        return "APPS_SCRIPT_URL is missing", 500

    # Gửi sang Apps Script ở nền
    threading.Thread(
        target=forward_to_apps_script,
        args=(body,),
        daemon=True
    ).start()

    # Trả LINE 200 ngay
    return "OK", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
