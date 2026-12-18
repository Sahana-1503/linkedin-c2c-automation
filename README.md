# LinkedIn C2C Recruitment & Outreach Automation System

An end-to-end recruitment and cold outreach automation system built using **Python, Playwright, Gmail SMTP/IMAP, CSV databases, and HTML/CSS**.

The application automates LinkedIn session management, targeted US-based Corp-to-Corp (C2C) job post discovery, recruiter email extraction, personalized email outreach, threaded follow-ups, inbox reply synchronization, and analytics reporting.

The system is designed to streamline recruiter outreach workflows while providing a safe Dry Run mode for testing without sending actual emails.

---

## Key Features

### 1. Session-Based LinkedIn Authentication
- Uses Playwright with a visible Chrome browser.
- Supports manual login, including 2FA and CAPTCHA.
- Saves browser session data and cookies in `session.json`.
- Reuses authenticated sessions without requiring repeated logins.
- Avoids storing LinkedIn credentials directly in the source code.

### 2. Targeted LinkedIn Post Scraping
- Searches LinkedIn posts for relevant C2C opportunities.
- Supports target roles such as Java Developer.
- Filters posts based on a last-24-hours search window.
- Identifies US-based job opportunities.
- Extracts post descriptions, recruiter details, and post URLs.

### 3. Spam and Location Filtering
- Excludes common bench-marketing phrases, including:
  - `hotlist`
  - `available consultants`
  - `on my bench`
- Filters non-US location indicators, including:
  - India
  - Pune
  - Noida
  - Canada
- Retains posts that match the configured target criteria.

### 4. Recruiter Email Extraction
- Uses Python regular expressions to identify email addresses.
- Extracts recruiter information from matching LinkedIn posts.
- Validates email address formats using regex.
- Stores extracted information in `recruiters.csv`.

**Email extraction pattern:**

```python
[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}
```

### 5. Personalized Cold Email Outreach
- Uses Gmail SMTP with STARTTLS.
- Generates personalized outreach emails.
- Matches job descriptions against configured `JD_KEYWORDS`.
- Adds relevant technical keywords to email content.
- Maintains an email sending history.
- Prevents duplicate outreach to the same recruiter for the same candidate.

### 6. Safe Dry Run Mode
- Simulates email dispatch without sending actual emails.
- Allows testing of email generation and workflow execution.
- Helps verify outreach logic before enabling live email delivery.

### 7. Threaded Email Follow-Ups
- Identifies previously contacted recruiters who have not replied.
- Generates follow-up emails using the original subject.
- Uses standard email threading headers:
  - `Message-ID`
  - `In-Reply-To`
  - `References`
- Maintains email conversation continuity in compatible email clients.

### 8. Gmail Reply Synchronization
- Uses Python `imaplib` with Gmail IMAP over SSL.
- Connects through `imap.gmail.com:993`.
- Searches inbox messages within the configured time window.
- Matches incoming sender addresses against outreach history.
- Updates the corresponding records with `replied = 1`.

### 9. HTML Analytics Dashboard
- Generates a dark-themed HTML analytics report.
- Tracks recruitment and outreach activities.
- Displays:
  - Total scraped recruiter leads.
  - Emails sent.
  - Follow-ups generated.
  - Recruiter replies.
  - Reply rate.
- Exports results to `analytics_report.html`.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Browser Automation | Playwright |
| Browser | Chromium / Google Chrome |
| Email Dispatch | Gmail SMTP (`smtplib`) |
| Reply Detection | Gmail IMAP (`imaplib`) |
| Data Storage | CSV Flat Files |
| Configuration Management | python-dotenv |
| Analytics Dashboard | HTML5, CSS3 |
| Pattern Matching | Python Regular Expressions |
| Data Processing | Python CSV / Pandas |
| Email Threading | RFC Email Message Headers |

---

## System Architecture

```text
                 LINKEDIN C2C AUTOMATION
                           |
                           v
                LinkedIn Authentication
                    (Playwright)
                           |
                           v
                 Session Management
                    (session.json)
                           |
                           v
                 LinkedIn Post Scraper
                           |
                           v
               Spam & Location Filtering
                           |
                           v
                 Recruiter Email Extraction
                           |
                           v
                    recruiters.csv
                           |
                           v
                Personalized Email Sender
                    (Gmail SMTP)
                           |
                           v
                 email_sent_history.csv
                           |
                +----------+----------+
                |                     |
                v                     v
          Follow-Up Sender       IMAP Reply Detector
                |                     |
                v                     v
          Threaded Emails       Reply Status Update
                |                     |
                +----------+----------+
                           |
                           v
                   Analytics Generator
                           |
                           v
                  analytics_report.html
```

---

## How the Automation Pipeline Works

### Step 1: LinkedIn Session Authentication

`linkedin_login.py` launches a visible Chrome browser using Playwright.

The operator manually completes LinkedIn authentication, including any required 2FA or CAPTCHA verification.

After successful login, the browser session is saved to `session.json` for reuse during subsequent scraping operations.

### Step 2: Targeted Job Post Scraping

`linkedin_scraper.py` loads the saved LinkedIn session and navigates to LinkedIn post search.

It searches for relevant C2C opportunities using configured job-role keywords and a 24-hour search filter.

The scraper applies:
- US location filtering.
- Non-US location exclusion.
- Bench-marketing spam detection.
- Target keyword matching.

### Step 3: Email Extraction and Storage

The scraper scans matching post descriptions using regular expressions to extract recruiter email addresses.

The extracted information is stored in `recruiters.csv`, including:

- Recruiter name.
- Company name (when available).
- Email address.
- Job role.
- Job description.
- LinkedIn post URL.
- Outreach status.

New records are initially marked as `pending`.

### Step 4: Personalized Email Dispatch

`gmail_sender.py` reads pending recruiter records and checks `email_sent_history.csv` to prevent duplicate outreach.

It generates personalized email content using relevant job-description keywords.

Emails can be processed in two modes:

- **Dry Run:** Simulates email dispatch without sending actual emails.
- **Live Mode:** Sends emails through Gmail SMTP using an App Password.

### Step 5: Threaded Follow-Ups

`followup_sender.py` identifies unreplied outreach records.

It generates follow-up messages using the original email subject and threading headers, allowing compatible email clients such as Gmail to associate follow-ups with the original conversation.

### Step 6: Gmail Reply Synchronization

`imap_reply_detector.py` connects to Gmail through IMAP SSL.

It checks incoming messages, matches recruiter email addresses against the outreach history, and updates the corresponding reply status.

### Step 7: Analytics Report Generation

`analytics.py` processes recruiter records and email history to calculate outreach metrics.

It generates a standalone HTML dashboard named `analytics_report.html` for reviewing recruitment and outreach performance.

---

## Project Structure

```text
c2c_automation/
│
├── clients/
│   └── Candidate resume templates
│
├── scratch/
│   └── Temporary processing files
│
├── .env
├── .gitignore
│
├── analytics.py
├── analytics_report.html
├── client_config.py
├── email_sent_history.csv
├── followup_sender.py
├── gmail_sender.py
├── imap_reply_detector.py
├── linkedin_login.py
├── linkedin_scraper.py
├── main.py
├── recruiters.csv
└── README.md
```

**Generated and local-only files:**

- `session.json` – LinkedIn browser session data.
- `.env` – Local email configuration and credentials.
- `venv/` – Python virtual environment.

These files should not be committed to GitHub.

---

## Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- Google Chrome or compatible Chromium browser.
- Gmail account.
- Gmail 2-Step Verification enabled.
- Gmail App Password for live SMTP/IMAP operations.

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd c2c_automation
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install playwright pandas python-dotenv beautifulsoup4 rich pypdf python-docx pdf2docx docx2pdf requests
```

Install the Playwright browser:

```bash
playwright install chromium
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
LINKEDIN_EMAIL=your_linkedin_email@example.com
LINKEDIN_PASSWORD=your_linkedin_password

GMAIL_EMAIL=your_gmail_address@gmail.com
GMAIL_APP_PASSWORD=your_16_character_app_password
```

**Important:** Never commit your `.env` file, browser session cookies, or other sensitive credentials to GitHub.

For Gmail, generate an App Password through your Google Account security settings. Do not use your regular Gmail password for SMTP/IMAP authentication.

### 5. Run the Application

```powershell
python main.py
```

---

## Interactive CLI Menu

The application provides an interactive command-line interface.

| Option | Action |
|---|---|
| 1 | Scrape LinkedIn Posts (24h, US, C2C) |
| 2 | Setup/Test LinkedIn Login Session |
| 3 | Send Outreach Emails (Dry Run) |
| 4 | Send Outreach Emails (Live Gmail SMTP) |
| 5 | Send Threaded Follow-Ups (Dry Run) |
| 6 | Synchronize Replies from Gmail (IMAP) |
| 7 | Export Analytics Dashboard |
| 8 | Exit |

---

## Verified Execution Results

The following workflow components were recorded as successfully tested in the latest dry-run execution.

| Workflow Component | Execution Result |
|---|---|
| LinkedIn Session Setup | PASSED |
| Cold Outreach Dispatch (Dry Run, 2 Records) | PASSED |
| Threaded Follow-Up Generation | PASSED |
| HTML Analytics Dashboard Export | PASSED |

**Note:** These results represent the recorded dry-run tests. They do not imply that live LinkedIn scraping, SMTP delivery, or IMAP synchronization has been fully validated in production.

---

## Viewing the Analytics Dashboard

After running the analytics export option, open the generated HTML report.

On Windows PowerShell:

```powershell
start chrome analytics_report.html
```

Alternatively, open `analytics_report.html` directly in any modern web browser.

---

## Design Highlights

- **Modular Architecture:** Separates authentication, scraping, filtering, email dispatch, follow-ups, reply synchronization, and analytics.
- **Session Persistence:** Reuses authenticated browser sessions through Playwright.
- **Duplicate Prevention:** Maintains CSV-based outreach history to reduce repeated recruiter contacts.
- **Safe Execution:** Provides Dry Run functionality before live email dispatch.
- **Email Threading:** Uses standard email headers to maintain conversation continuity.
- **Lightweight Storage:** Uses CSV files without requiring a separate database server.
- **Credential Isolation:** Stores sensitive configuration outside the source code using environment variables.
- **Reporting:** Generates an independent HTML analytics dashboard.

---

## Future Enhancements

- AI-powered resume customization using Gemini, Groq, or OpenRouter APIs.
- Interactive web frontend using Flask or FastAPI with React.
- Migration from CSV storage to SQLite or PostgreSQL.
- Automated scheduling using Windows Task Scheduler or cron.
- Improved retry handling and error logging.
- Advanced recruiter and company classification.
- Enhanced email engagement and response analytics.

---

## Responsible Use and Limitations

- LinkedIn automation must comply with LinkedIn's User Agreement and applicable platform restrictions.
- Use authorized and permitted methods for accessing publicly available or account-accessible information.
- Respect applicable privacy, data protection, and anti-spam regulations.
- Verify recruiter contact details and job requirements before sending outreach.
- Use Dry Run mode to test workflows before enabling live email delivery.
- Do not send unsolicited bulk emails or repeatedly contact recruiters who have opted out.

---

## Author

**Developed as an API C2C Internship Assessment Project.**

The project demonstrates practical implementation of:

- Python automation and scripting.
- Browser automation using Playwright.
- Regex-based data extraction.
- Gmail SMTP and IMAP integration.
- CSV-based data management.
- Email personalization and threading.
- Modular backend workflow design.
- HTML/CSS-based analytics reporting.

**Project Objective:** To develop an automated recruitment outreach pipeline that simplifies C2C opportunity discovery, recruiter communication, follow-up management, and outreach performance tracking.
