#!/usr/bin/env python3
import requests
import smtplib
from email.mime.text import MIMEText
import time
import subprocess
from datetime import datetime

# ======================
# CONFIG (edit here)
# ======================
TELEGRAM_TOKEN = "7656618321:AAG3G9e_zUjEeHHBAocPpBQ2xcNGdBpGLKk"
ADMIN_ID = 7613646047   # अपना Telegram user_id डालो
GMAIL_USER = "yourgmail@gmail.com"
GMAIL_APP_PASSWORD = "your-app-password"   # Gmail App Password
TO_EMAIL = "sales@cloudways.com"           # Cloudways team email
LOG_FILE = "cloudways_log.txt"             # Log file

# Telegram API URL
BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

# ======================
# Gmail Sender Function
# ======================
def send_approval_email():
    subject = "Request for Cloudways Account Approval"
    body = """Hello Cloudways Team,

I have recently created an account and would like to get approval at the earliest.
I am planning to use Cloudways for my development and hosting projects.

Thank you,
Regards,
Your Name
"""
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = GMAIL_USER
    msg["To"] = TO_EMAIL

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_USER, TO_EMAIL, msg.as_string())
        server.quit()
        log_action("✅ Approval email sent successfully!")
        return "✅ Approval email sent successfully!"
    except Exception as e:
        log_action(f"❌ Error: {e}")
        return f"❌ Error: {e}"

# ======================
# Logging Function
# ======================
def log_action(text):
    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {text}\n")

# ======================
# Telegram Functions
# ======================
def get_updates(offset=None):
    url = BASE_URL + "/getUpdates"
    if offset:
        url += f"?offset={offset}"
    try:
        return requests.get(url).json()
    except Exception:
        return {}

def send_message(chat_id, text):
    url = BASE_URL + "/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print(f"Send message error: {e}")

# ======================
# Run Binary Function
# ======================
def run_binary(ip, port, duration):
    try:
        # Example binary: ./ipx ip port time
        cmd = ["./lol", ip, port, duration]
        subprocess.Popen(cmd)
        log_action(f"▶️ Binary started: {' '.join(cmd)}")
        return f"▶️ Binary started with: {ip} {port} {duration}"
    except Exception as e:
        log_action(f"❌ Binary run error: {e}")
        return f"❌ Error running binary: {e}"

# ======================
# Main Bot Loop
# ======================
def main():
    print("🚀 Cloudways Approval + Binary Bot Started")
    log_action("Bot started successfully.")
    last_update_id = None

    while True:
        updates = get_updates(last_update_id)
        if "result" in updates:
            for update in updates["result"]:
                last_update_id = update["update_id"] + 1
                if "message" in update:
                    chat_id = update["message"]["chat"]["id"]
                    user_id = update["message"]["from"]["id"]
                    text = update["message"].get("text", "")

                    if text == "/start":
                        send_message(chat_id, "🚀 Bot Ready!\nUse:\n/approve → Send Cloudways mail\n/run ip port time → Run binary")
                        log_action(f"/start used by {user_id}")

                    elif text == "/approve":
                        if user_id == ADMIN_ID:
                            status = send_approval_email()
                            send_message(chat_id, status)
                        else:
                            send_message(chat_id, "⛔ Not Authorized")
                            log_action(f"Unauthorized /approve attempt by {user_id}")

                    elif text.startswith("/run"):
                        if user_id == ADMIN_ID:
                            parts = text.split()
                            if len(parts) == 4:
                                _, ip, port, duration = parts
                                status = run_binary(ip, port, duration)
                                send_message(chat_id, status)
                            else:
                                send_message(chat_id, "⚠️ Usage: /run ip port time")
                        else:
                            send_message(chat_id, "⛔ Not Authorized")
                            log_action(f"Unauthorized /run attempt by {user_id}")

        time.sleep(2)

if __name__ == "__main__":
    main()
