import csv
import os
import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

HISTORY_CSV = "email_sent_history.csv"

def send_followups(days_wait=7, dry_run=True):
    if not os.path.exists(HISTORY_CSV):
        print("[ERROR] email_sent_history.csv not found. Send initial emails first.")
        return

    gmail_user = os.getenv("GMAIL_EMAIL")
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD")
    cutoff = datetime.now() - timedelta(days=days_wait)

    with open(HISTORY_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        fieldnames = f.readline() if not rows else list(rows[0].keys())

    updated = 0
    server = None
    if not dry_run:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(gmail_user, gmail_pass)

    for row in rows:
        if row["email_sent_status"] not in ("sent", "dry_run"):
            continue
        if int(row.get("followup_count", 0)) > 0 or int(row.get("replied", 0)) == 1:
            continue

        sent_dt = datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
        # For quick demo testing, set days_wait=0 when calling from menu
        if sent_dt > cutoff:
            continue

        subject = f"Re: {row['subject']}"
        body = (
            f"Hi {row['recruiter_name']},\n\n"
            f"Following up on my previous note regarding the {row['role']} C2C role.\n"
            f"Please let me know if this position is still open or if you'd like to discuss further.\n\n"
            f"Best regards,\n{row['candidate']}"
        )

        if dry_run:
            print(f"[DRY RUN] Follow-up -> {row['recruiter_email']} | {subject} (In-Reply-To: {row['message_id']})")
        else:
            msg = EmailMessage()
            msg["From"] = gmail_user
            msg["To"] = row["recruiter_email"]
            msg["Subject"] = subject
            msg["In-Reply-To"] = row["message_id"]
            msg["References"] = row["message_id"]
            msg.set_content(body)
            server.send_message(msg)
            print(f"[SENT] Follow-up sent to {row['recruiter_email']}")

        row["followup_count"] = str(int(row.get("followup_count", 0)) + 1)
        row["last_followup_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        updated += 1

    if server:
        server.quit()

    if rows:
        with open(HISTORY_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(f"[DONE] Processed {updated} follow-up(s).")