import requests
import time
import json

import re
from datetime import datetime, timezone

from playwright.sync_api import sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urlunparse
from urllib.robotparser import RobotFileParser
from collections import deque
from pathlib import Path

BASE_URL = "https://www.bankofamerica.com/credit-cards/"

DOMAIN = "www.bankofamerica.com"

MAX_PAGES = 30
REQUEST_DELAY = 2

HEADERS = {"User-Agent": "CardAssistLearningBot/1.0"}

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

failures = []

robots = RobotFileParser()

# Check website crawling permissions
def load_robots():
    robots.set_url("https://www.bankofamerica.com/robots.txt")
    try:
        robots.read()
        return True
    except Exception as e:
        print("Unable to check robots.txt:", e)
        return False

# Normalize URLs
def normalize_url(url):
    parsed = urlparse(url)
    return urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        "",
        "",
        ""
    ))

# Check whether a URL is relevant
def is_relevant_url(url):

    parsed = urlparse(url)

    path = parsed.path.lower()

    if parsed.scheme != "https":
        return False

    if parsed.netloc != DOMAIN:
        return False

    if not path.startswith("/credit-cards/"):
        return False

    # Ignore Spanish pages
    if "es" in path.split("/"):
        return False

    # Ignore invalid template URLs
    invalid_characters = [
        "{",
        "}",
        "%7b",
        "%7d",
        " "
    ]

    if any(char in path for char in invalid_characters):
        return False

    # Ignore unrelated or restricted pages
    excluded_keywords = [
        "login",
        "signin",
        "apply",
        "application",
        "enroll",
        "secure",
        ".pdf",
        "manage-your-credit-card-account",
        "manage-credit-card-pin",
        "credit-card-account-information-faq"
    ]

    if any(word in path for word in excluded_keywords):
        return False

    return True

# Fetch webpage content
def fetch_page(url, page):

    if not robots.can_fetch(
        HEADERS["User-Agent"], url
    ):
        failures.append({
            "url": url,
            "error": "Disallowed by robots.txt"
        })

        return None

    try:

        print(f"Fetching: {url}")

        response = page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        if response is None:
            failures.append({
                "url": url,
                "error": "No response received"
            })

            return None

        if response.status >= 400:

            failures.append({
                "url": url,
                "error": f"HTTP {response.status}"
            })

            return None

        if not is_relevant_url(page.url):
            failures.append({
                "url": url,
                "error": "Redirected outside permitted scope"
            })

            return None

        page.wait_for_timeout(8000)

        visible_text = page.locator("body").inner_text()

        restriction_messages = [
            "access denied",
            "verify you are human",
            "too many requests",
            "unusual traffic"
        ]

        if any(
            message in visible_text.lower()
            for message in restriction_messages
        ):
            failures.append({
                "url": url,
                "error": "Possible access restriction"
            })

            return None

        return page.content()

    except PlaywrightTimeoutError:

        failures.append({
            "url": url,
            "error": "Page loading timeout"
        })

        return None

    except Exception as e:

        failures.append({
            "url": url,
            "error": str(e)
        })

        return None

    finally:

        time.sleep(REQUEST_DELAY)
        
# Discover relevant hyperlinks
def extract_links(html, current_url):

    soup = BeautifulSoup(html, "html.parser")

    links = set()

    for tag in soup.find_all("a", href=True):

        href = tag["href"]

        absolute_url = urljoin(
            current_url, href
        )

        clean_url = normalize_url(absolute_url)

        if is_relevant_url(clean_url):
            links.add(clean_url)

    return links

# Crawl relevant pages
def crawl_website():

    queue = deque([BASE_URL])

    visited = set()
    discovered = {BASE_URL}

    successful_pages = []
    scraped_records = []

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=True
        )

        try:

            page = browser.new_page(
                user_agent=HEADERS["User-Agent"]
            )
            def check_navigation(route):

                request = route.request

                if request.is_navigation_request():

                    target_url = request.url

                    if (
                        not is_relevant_url(target_url)
                        or not robots.can_fetch(
                            HEADERS["User-Agent"],
                            target_url
                        )
                    ):
                        route.abort()
                        return

                route.continue_()


            page.route("**/*", check_navigation)

            while queue and len(visited) < MAX_PAGES:

                url = queue.popleft()

                if url in visited:
                    continue

                visited.add(url)

                html = fetch_page(url, page)

                if not html:
                    continue

                source_url = page.url

                successful_pages.append(source_url)

                try:

                    record = scrape_page(
                        html,
                        source_url
                    )

                    if record:

                        scraped_records.append(record)

                        print(
                            "Extracted:",
                            record["card_name"]
                        )

                    else:

                        failures.append({
                            "url": source_url,
                            "error": "Empty scraped content"
                        })

                except Exception as e:

                    failures.append({
                        "url": source_url,
                        "error": f"Scraping failed: {e}"
                    })

                links = extract_links(
                    html,
                    source_url
                )

                for link in sorted(links):

                    if link not in discovered:

                        discovered.add(link)
                        queue.append(link)

        finally:

            browser.close()

    return successful_pages, scraped_records

# Save results into JSON
def save_results(pages):

    with open(
        DATA_DIR / "discovered_urls.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(pages, file, indent=4)

    with open(
        DATA_DIR / "crawl_failures.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(failures, file, indent=4)


def extract_card_name(soup):

    heading = soup.find("h1")

    if heading:
        return heading.get_text(
            separator=" ",
            strip=True
        )

    if soup.title:
        return soup.title.get_text(strip=True)

    return ""


def extract_category(url, card_name):

    text = f"{url} {card_name}".lower()

    categories = {
        "Cash Back": [
            "cash-back",
            "cash-rewards",
            "cash back",
            "cash rewards"
        ],
        "Airline Rewards": [
            "airline",
            "alaska",
            "atmos"
        ],
        "Travel Rewards": [
            "travel",
            "premium-rewards",
            "premium rewards"
        ],
        "Credit Building": [
            "secured",
            "credit-building",
            "build credit",
            "build-credit"
         ],
        "Lower Interest Rate": [
            "low-interest",
            "lower-interest",
            "low interest",
            "lower interest",
            "bankamericard"
        ],
        "Student Credit Cards": [
            "student"
        ],

        "Points Rewards": [
            "point-rewards",
            "points rewards"
        ],

        "Balance Transfer": [
        "balance-transfers",
        "balance transfer"
        ]
    }

    for category, keywords in categories.items():

        if any(keyword in text for keyword in keywords):
            return category

    return ""

def extract_description(soup):

    meta = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    if meta and meta.get("content"):

        return meta["content"].strip()

    return ""

def extract_main_content(soup):

    unwanted_tags = [
        "script",
        "style",
        "noscript",
        "nav",
        "iframe",
        "svg",
        "template"
    ]

    for tag in soup.find_all(unwanted_tags):
        tag.decompose()

    hidden_elements = soup.select(
        '[hidden], [aria-hidden="true"]'
    )

    for element in hidden_elements:
        element.decompose()

    main_content = (
        soup.find("main")
        or soup.find(attrs={"role": "main"})
        or soup.body
    )

    if not main_content:
        return ""

    text = main_content.get_text(
        separator="\n",
        strip=True
    )

    lines = []

    for line in text.splitlines():

        line = re.sub(r"\s+", " ", line).strip()

        if line:
            lines.append(line)

    return "\n".join(lines)

def extract_sections(text):

    features = []
    benefits = []
    rates_fees = []

    feature_keywords = [
        "feature",
        "security",
        "contactless",
        "digital wallet",
        "online banking"
    ]

    benefit_keywords = [
        "reward",
        "cash back",
        "points",
        "bonus",
        "benefit",
        "welcome offer",
        "statement credit",
        "miles",
        "introductory offer",
        "online bonus",
        "bonus cash",
        "bonus points"
    ]

    fee_keywords = [
        "annual fee",
        "apr",
        "interest rate",
        "balance transfer",
        "transaction fee",
        "late payment",
        "rates and fees",
        "variable apr",
        "intro apr",
        "purchase apr",
        "foreign transaction"
    ]

    for line in text.splitlines():

        lower_line = line.lower()

        if any(word in lower_line for word in feature_keywords):
            features.append(line)

        if any(word in lower_line for word in benefit_keywords):
            benefits.append(line)

        if any(word in lower_line for word in fee_keywords):
            rates_fees.append(line)

    return {
        "features": list(dict.fromkeys(features)),
        "benefits": list(dict.fromkeys(benefits)),
        "rates_fees": list(dict.fromkeys(rates_fees))
    }

def validate_records(records):

    valid_records = []

    seen_urls = set()

    for record in records:

        source_url = record.get("source_url", "").strip()

        content = record.get("content", "").strip()

        if not source_url or not content:
            continue

        if source_url in seen_urls:
            continue

        seen_urls.add(source_url)

        valid_records.append(record)

    return valid_records

def print_dataset_summary(records):

    print("\n==== DATASET SUMMARY ====")

    print("Total records:", len(records))

    total_characters = sum(
        len(record["content"])
        for record in records
    )

    print("Total characters:", total_characters)

    if records:

        print(
            "Average characters per page:",
            total_characters // len(records)
        )

    print("\nExtracted pages:\n")

    for index, record in enumerate(records, start=1):

        print(
            f"{index}. {record['card_name']} "
            f"| Characters: {len(record['content'])}"
        )

    print("========")

def scrape_page(html, url):

    soup = BeautifulSoup(html, "html.parser")

    card_name = extract_card_name(soup)

    category = extract_category(url, card_name)

    description = extract_description(soup)

    content = extract_main_content(soup)

    if not content.strip():
        return None

    sections = extract_sections(content)

    record = {
        "card_name": card_name,
        "category": category,
        "description": description,
        "features": sections["features"],
        "benefits": sections["benefits"],
        "rates_fees": sections["rates_fees"],
        "content": content,
        "source_url": url,
        "scraped_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return record


def save_scraped_records(records):

    output_file = Path("scraped_cards.json")

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            records,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Scraped data saved to: {output_file}")

# Main execution
if __name__ == "__main__":

    print("Starting web crawler and scraper...\n")

    if not load_robots():

        print(
            "Crawling stopped: permissions unavailable."
        )

    else:

        pages, records = crawl_website()

        save_results(pages)

        records = validate_records(records)

        print("\nCrawling and scraping completed!")

        print("Successful pages:", len(pages))

        print("Recorded failures:", len(failures))

        print("Valid scraped records:", len(records))

        if records:

            save_scraped_records(records)

            print_dataset_summary(records)

        else:

            print("No useful content extracted.")