import csv
import email
import imaplib
import os
from datetime import datetime, timedelta
from email.utils import parseaddr
from dotenv import load_dotenv

load_dotenv()

HISTORY_CSV = "email_sent_history.csv"

def check_replies():
    if not os.path.exists(HISTORY_CSV):
        print("[ERROR] email_sent_history.csv not found.")
        return

    gmail_user = os.getenv("GMAIL_EMAIL")
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD")
    if not gmail_user or not gmail_pass:
        print("[ERROR] Set GMAIL_EMAIL and GMAIL_APP_PASSWORD in .env first.")
        return

    with open(HISTORY_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    pending_emails = {
        r["recruiter_email"].lower()
        for r in rows
        if r.get("replied", "0") == "0"
    }
    if not pending_emails:
        print("[INFO] No unreplied emails to check.")
        return

    since_date = (datetime.now() - timedelta(days=30)).strftime("%d-%b-%Y")
    mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    mail.login(gmail_user, gmail_pass)
    mail.select("INBOX", readonly=True)

    _, data = mail.search(None, f'(SINCE "{since_date}")')
    msg_ids = data[0].split()
    replied_senders = set()

    for mid in msg_ids[-100:]:  # Check latest 100 messages
        _, msg_data = mail.fetch(mid, "(RFC822.HEADER)")
        raw_header = msg_data[0][1]
        msg = email.message_from_bytes(raw_header)
        sender_addr = parseaddr(msg.get("From", ""))[1].lower()
        if sender_addr in pending_emails:
            replied_senders.add(sender_addr)

    mail.logout()

    matched_count = 0
    for r in rows:
        if r["recruiter_email"].lower() in replied_senders:
            r["replied"] = "1"
            matched_count += 1

    if rows:
        with open(HISTORY_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(f"[SUCCESS] Synced replies. Marked {matched_count} recruiter(s) as replied=1.")