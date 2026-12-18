from playwright.sync_api import sync_playwright

def setup_linkedin_session():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, channel="chrome")
        context = browser.new_context()
        page = context.new_page()
        page.goto("https://www.linkedin.com/login")

        print("Please log in manually in the opened browser window.")
        print("Once you see your LinkedIn feed, press ENTER here in the terminal...")
        input()

        context.storage_state(path="session.json")
        print("[SUCCESS] Saved session state to session.json")
        browser.close()

if __name__ == "__main__":
    setup_linkedin_session()