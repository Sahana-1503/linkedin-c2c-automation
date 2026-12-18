from client_config import CLIENTS, CANDIDATE_ROLES
from linkedin_login import setup_linkedin_session
from linkedin_scraper import scrape_linkedin_posts
from gmail_sender import send_outreach
from followup_sender import send_followups
from imap_reply_detector import check_replies
from analytics import generate_analytics_report

def main():
    candidate_key = "demo_candidate"
    candidate = CLIENTS[candidate_key]
    role = CANDIDATE_ROLES[candidate_key]["primary_role"]

    while True:
        print("\n=== API C2C Automation Console ===")
        print("1. Scrape LinkedIn Posts (24h, US, C2C)")
        print("2. Setup/Test LinkedIn Login Session (session.json)")
        print("3. Send Outreach Emails (Dry Run / Safe Demo)")
        print("4. Send Outreach Emails (LIVE Gmail SMTP)")
        print("5. Send Threaded Follow-Ups (Dry Run Demo)")
        print("6. Sync Replies from Gmail (IMAP)")
        print("7. Export Analytics Dashboard (HTML)")
        print("8. Exit")

        choice = input("Select an option (1-8): ").strip()

        if choice == "1":
            scrape_linkedin_posts(role)
        elif choice == "2":
            setup_linkedin_session()
        elif choice == "3":
            send_outreach(candidate, dry_run=True)
        elif choice == "4":
            confirm = input("Type SEND to dispatch live emails: ").strip()
            if confirm == "SEND":
                send_outreach(candidate, dry_run=False)
            else:
                print("Cancelled.")
        elif choice == "5":
            send_followups(days_wait=0, dry_run=True)
        elif choice == "6":
            check_replies()
        elif choice == "7":
            generate_analytics_report()
        elif choice == "8":
            print("Exiting...")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()