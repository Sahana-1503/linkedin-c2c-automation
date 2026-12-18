import csv
import os
import re
from datetime import datetime
from urllib.parse import quote
from playwright.sync_api import sync_playwright
from client_config import NON_USA_INDICATORS, BENCH_MARKETING_PHRASES

RECRUITERS_CSV = "recruiters.csv"
CSV_HEADERS = [
    "recruiter_name", "recruiter_email", "role",
    "post_url", "job_description", "email_sent_status", "timestamp"
]

def ensure_csv():
    if not os.path.exists(RECRUITERS_CSV):
        with open(RECRUITERS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)

def extract_emails(text):
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    return list(set(re.findall(pattern, text)))

def is_valid_us_c2c_post(text):
    lower = text.lower()
    if any(word in lower for word in NON_USA_INDICATORS):
        return False
    if any(phrase in lower for phrase in BENCH_MARKETING_PHRASES):
        return False
    return True

def scrape_linkedin_posts(role):
    ensure_csv()
    query = f'{role} + C2C -hotlist -fulltime -"available consultants" -Bench'
    encoded_query = quote(query)
    # Last 24h + sorted by date + US geoUrn
    search_url = (
        f"https://www.linkedin.com/search/results/content/"
        f"?keywords={encoded_query}&datePosted=%22past-24h%22&sortBy=%22date_posted%22"
    )

    saved_count = 0
    with sync_playwright() as p:
        if not os.path.exists("session.json"):
            print("[ERROR] session.json not found. Run Option 2 (Login Setup) first.")
            return

        browser = p.chromium.launch(headless=False, channel="chrome")
        context = browser.new_context(storage_state="session.json")
        page = context.new_page()
        page.goto(search_url, wait_until="domcontentloaded")
        page.wait_for_timeout(4000)

        for _ in range(6):
            page.mouse.wheel(0, 2500)
            page.wait_for_timeout(2000)

        posts = page.locator("div.feed-shared-update-v2")
        count = posts.count()
        print(f"[INFO] Found {count} post card(s) on page.")

        with open(RECRUITERS_CSV, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for i in range(count):
                card = posts.nth(i)
                text = card.inner_text()
                emails = extract_emails(text)
                if not emails or not is_valid_us_c2c_post(text):
                    continue

                author_el = card.locator("span.update-components-actor__name").first
                author_name = author_el.inner_text().strip() if author_el.count() > 0 else "Unknown"

                for email in emails:
                    writer.writerow([
                        author_name,
                        email,
                        role,
                        search_url,
                        text.replace("\n", " ")[:1000],
                        "pending",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ])
                    saved_count += 1

        browser.close()
    print(f"[SUCCESS] Saved {saved_count} pending recruiter record(s) to {RECRUITERS_CSV}")