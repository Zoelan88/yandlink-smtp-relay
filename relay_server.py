import os
import smtplib
from email.message import EmailMessage
from flask import Flask, request, jsonify

app = Flask(__name__)

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.qiye.aliyun.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
SMTP_USER = os.getenv("SMTP_USER", "bella@yandlink.com")
SMTP_PASS = os.getenv("SMTP_PASS", "")
RELAY_TOKEN = os.getenv("RELAY_TOKEN", "")


@app.route("/send", methods=["POST"])
def send_email():
    if RELAY_TOKEN:
        auth_header = request.headers.get("Authorization", "")
        if auth_header != f"Bearer {RELAY_TOKEN}":
            return jsonify({"ok": False, "error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    to_addr = (data.get("to") or "").strip()
    subject = (data.get("subject") or "").strip()
    html_body = data.get("htmlBody") or ""
    from_email = (data.get("fromEmail") or SMTP_USER).strip()
    from_name = (data.get("fromName") or "Bella").strip()

    if not to_addr or not subject:
        return jsonify({"ok": False, "error": "Missing 'to' or 'subject'"}), 400

    if not SMTP_PASS:
        return jsonify({"ok": False, "error": "SMTP_PASS is not configured"}), 500

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = f"{from_name} <{from_email}>"
        msg["To"] = to_addr
        msg.set_content("請使用支援 HTML 的郵件軟體檢視此通知。")
        msg.add_alternative(html_body, subtype="html")

        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20) as server:
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(msg)
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(msg)

        return jsonify({"ok": True, "message": "Email sent"}), 200

    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)