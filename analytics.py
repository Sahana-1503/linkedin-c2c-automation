import csv
import os

def generate_analytics_report():
    total_scraped = 0
    total_sent = 0
    total_followups = 0
    total_replied = 0

    if os.path.exists("recruiters.csv"):
        with open("recruiters.csv", "r", encoding="utf-8") as f:
            total_scraped = sum(1 for _ in csv.DictReader(f))

    if os.path.exists("email_sent_history.csv"):
        with open("email_sent_history.csv", "r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total_sent += 1
                total_followups += int(r.get("followup_count", 0))
                total_replied += int(r.get("replied", 0))

    reply_rate = round((total_replied / total_sent) * 100, 1) if total_sent else 0

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>C2C Outreach Analytics</title>
  <style>
    body {{ font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 40px; }}
    h1 {{ color: #38bdf8; }}
    .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-top: 25px; }}
    .card {{ background: #1e293b; padding: 20px; border-radius: 10px; border: 1px solid #334155; }}
    .num {{ font-size: 32px; font-weight: bold; color: #38bdf8; }}
    .label {{ color: #94a3b8; margin-top: 5px; font-size: 14px; }}
  </style>
</head>
<body>
  <h1>API C2C Outreach Analytics Report</h1>
  <div class="grid">
    <div class="card"><div class="num">{total_scraped}</div><div class="label">Scraped Recruiters</div></div>
    <div class="card"><div class="num">{total_sent}</div><div class="label">Emails Processed</div></div>
    <div class="card"><div class="num">{total_followups}</div><div class="label">Follow-Ups Sent</div></div>
    <div class="card"><div class="num">{reply_rate}%</div><div class="label">Reply Rate ({total_replied})</div></div>
  </div>
</body>
</html>"""

    with open("analytics_report.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("[SUCCESS] Generated analytics_report.html — open it in your browser!")