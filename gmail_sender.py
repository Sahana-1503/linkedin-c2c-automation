import csv
import os
import smtplib
import time
from datetime import datetime
from email.message import EmailMessage
from email.utils import make_msgid
from dotenv import load_dotenv
from client_config import JD_KEYWORDS

load_dotenv()

HISTORY_CSV = "email_sent_history.csv"
HISTORY_HEADERS = [
    "recruiter_name", "recruiter_email", "role", "post_url", "candidate",
    "email_sent_status", "timestamp", "subject", "message_id",
    "followup_count", "last_followup_at", "replied"
]

def ensure_history_csv():
    if not os.path.exists(HISTORY_CSV):
        with open(HISTORY_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(HISTORY_HEADERS)

def get_already_sent_emails(candidate_name):
    ensure_history_csv()
    sent = set()
    with open(HISTORY_CSV, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["candidate"] == candidate_name and row["email_sent_status"] == "sent":
                sent.add(row["recruiter_email"].lower())
    return sent

def build_keyword_hook(jd_text):
    matches = [kw for kw in JD_KEYWORDS if kw.lower() in jd_text.lower()][:3]
    if matches:
        return f"My hands-on experience with {', '.join(matches)} maps directly to what you are looking for."
    return "My hands-on experience aligns closely with your current requirement."

def send_outreach(candidate, dry_run=True):
    ensure_history_csv()
    if not os.path.exists("recruiters.csv"):
        print("[ERROR] recruiters.csv not found. Run scraping first.")
        return

    gmail_user = os.getenv("GMAIL_EMAIL")
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD")
    already_sent = get_already_sent_emails(candidate["name"])

    with open("recruiters.csv", "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    server = None
    if not dry_run:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(gmail_user, gmail_pass)

    sent_count = 0
    with open(HISTORY_CSV, "a", newline="", encoding="utf-8") as hf:
        writer = csv.writer(hf)
        for row in rows:
            email_addr = row["recruiter_email"].strip().lower()
            if row["email_sent_status"] != "pending" or email_addr in already_sent:
                continue

            subject = f"C2C Application: {row['role']} – {candidate['name']}"
            hook = build_keyword_hook(row["job_description"])
            body = (
                f"Hi {row['recruiter_name']},\n\n"
                f"I came across your recent LinkedIn post for the {row['role']} C2C role.\n"
                f"{hook}\n\n"
                f"Candidate Summary:\n"
                f"- Location: {candidate['location']} (Relocation: {candidate['relocation']})\n"
                f"- Work Auth: {candidate['work_auth']}\n"
                f"- Availability: {candidate['availability']}\n\n"
                f"Please let me know a good time to connect.\n\n"
                f"Best regards,\n{candidate['name']}\n{candidate['phone']}"
            )

            msg_id = make_msgid()
            if dry_run:
                print(f"[DRY RUN] Would send to {email_addr} | Subject: {subject}")
            else:
                msg = EmailMessage()
                msg["From"] = gmail_user
                msg["To"] = email_addr
                msg["Subject"] = subject
                msg["Message-ID"] = msg_id
                msg.set_content(body)
                server.send_message(msg)
                print(f"[SENT] Email sent to {email_addr}")
                time.sleep(3)  # Anti-throttling delay

            writer.writerow([
                row["recruiter_name"], email_addr, row["role"], row["post_url"],
                candidate["name"], "sent" if not dry_run else "dry_run",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"), subject,
                msg_id, 0, "", 0
            ])
            already_sent.add(email_addr)
            sent_count += 1

    if server:
        server.quit()
    print(f"[DONE] Processed {sent_count} outreach email(s).")