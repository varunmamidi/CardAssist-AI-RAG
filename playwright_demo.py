from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from pathlib import Path
from crawler import load_robots, robots, HEADERS


URL = (
    "https://www.bankofamerica.com/"
    "credit-cards/cash-back-credit-cards/"
)


def test_dynamic_scraping():

    if not load_robots():
        print("Crawling permissions unavailable.")
        return

    if not robots.can_fetch(HEADERS["User-Agent"], URL):
        print("Crawling disallowed.")
        return

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        try:

            page = browser.new_page(
                user_agent=HEADERS["User-Agent"]
            )

            print("Opening website...")

            response = page.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            if response is None or response.status >= 400:
                print("Website unavailable or access restricted.")
                return

            print("Waiting for dynamic content...")

            page.wait_for_timeout(8000)

            html = page.content()

            soup = BeautifulSoup(html, "html.parser")

            for tag in soup.find_all(
                ["script", "style", "noscript", "svg"]
            ):
                tag.decompose()

            text = soup.get_text(
                separator="\n",
                strip=True
            )

            Path("data").mkdir(exist_ok=True)

            Path("data/rendered_content.txt").write_text(
                text,
                encoding="utf-8"
            )

            print("\nExtracted characters:", len(text))

            keywords = [
                "Customized Cash Rewards",
                "Unlimited Cash Rewards",
                "Annual Fee",
                "APR",
                "Welcome Bonus"
            ]

            print("\nKeyword verification:")

            for keyword in keywords:

                found = keyword.lower() in text.lower()

                print(f"{keyword}: {found}")

            print("\nContent saved successfully.")

        finally:
            browser.close()


if __name__ == "__main__":
    test_dynamic_scraping()