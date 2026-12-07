import json
import re
import unicodedata

from pathlib import Path

RAW_JSON = Path("scraped_cards.json")

RENDERED_FILE = Path("data/rendered_content.txt")

OUTPUT_FILE = Path("data/cleaned_cards.json")

SOURCE_URL = (
    "https://www.bankofamerica.com/"
    "credit-cards/cash-back-credit-cards/"
)

def normalize_text(text):

    text = unicodedata.normalize("NFKC", text)

    text = text.replace("\u2060", "")
    text = text.replace("\u200b", "")
    text = text.replace("Â®", "®")

    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


def clean_category_content(text):

    text = normalize_text(text)

    unwanted_lines = {
        "skip to main content",
        "bank of america",
        "sign in",
        "log in",
        "locations",
        "en español",
        "show/hide",
        "menu",
        "related links",
        "see more",
        "product information",
        "remove",
        "compare",
        "reset",
        "cancel",
        "view cards",
        "close",
        "go",
        "*",
        "visit our homepage",
        "visit credit card homepage"
    }

    unwanted_patterns = [
        "temporarily unavailable",
        "placeholder - hidden",
        "{card_name}",
        "you can only compare",
        "enter your zip code",
        "enter only 5 digits"
    ]

    cleaned_lines = []

    for line in text.splitlines():

        line = line.strip()

        lower_line = line.lower()

        if not line:
            continue

        if lower_line == "expand all panels":
            break

        if lower_line in unwanted_lines:
            continue

        if any(
            pattern in lower_line
            for pattern in unwanted_patterns
        ):
            continue

        cleaned_lines.append(line)

    return "\n".join(
        dict.fromkeys(cleaned_lines)
    )

def load_category_records():

    with RAW_JSON.open(
        "r",
        encoding="utf-8"
    ) as file:

        records = json.load(file)

    cleaned_records = []

    for record in records:

        content = clean_category_content(
            record.get("content", "")
        )

        if not content:
            continue

        cleaned_records.append({
            "record_type": "category",
            "card_name": record["card_name"],
            "category": record.get("category", ""),
            "description": record.get("description", ""),
            "content": content,
            "source_url": record["source_url"],
            "scraped_at": record.get("scraped_at")
        })

    return cleaned_records

def extract_product_blocks(text):

    text = normalize_text(text)

    sections = re.split(
        r"Add to compare",
        text,
        flags=re.IGNORECASE
    )

    blocks = []

    for section in sections:

        if "Show More" not in section:
            continue

        if "Terms & Conditions" not in section:
            continue

        block = section.split(
            "Terms & Conditions", 1
        )[0]

        blocks.append(block.strip())

    return blocks

def extract_product_name(block):

    parts = re.split(
        r"Show More\s+Show Less\s+",
        block,
        maxsplit=1,
        flags=re.IGNORECASE
    )

    details = parts[-1].strip()

    pattern = (
        r"^(.+?(?:"
        r"credit\s+card(?:\s+for\s+students)?"
        r"|visa\s*®?\s+card"
        r"|mastercard\s*®?"
        r"))"
    )

    match = re.search(
        pattern,
        details,
        flags=re.IGNORECASE | re.DOTALL
    )

    if not match:
        return ""

    name = re.sub(
        r"\s+",
        " ",
        match.group(1)
    )

    return name.strip()

def identify_product_category(name):

    name = name.lower()

    if "secured" in name:
        return "Credit Building"

    if "student" in name:
        return "Student Credit Cards"

    if "atmos" in name:
        return "Airline Rewards"

    if "cash rewards" in name:
        return "Cash Back"

    if "travel rewards" in name:
        return "Travel Rewards"

    if "premium rewards" in name:
        return "Travel Rewards"

    if "bankamericard" in name:
        return "Lower Interest Rate"

    if "royal one" in name:
        return "Cruise Rewards"

    if "norwegian" in name:
        return "Cruise Rewards"

    if "allways" in name:
        return "Airline Rewards"

    if "air france" in name:
        return "Airline Rewards"

    return ""


def extract_financial_details(content):

    percentages = re.findall(
        r"\d+(?:\.\d+)?\s*%",
        content
    )

    monetary_amounts = re.findall(
        r"\$\s*\d[\d,]*(?:\.\d+)?",
        content
    )

    apr_match = re.search(
        r"Variable APR that['’]?s currently\s*"
        r"(\d+(?:\.\d+)?%"
        r"(?:\s*(?:to|-|–)\s*"
        r"\d+(?:\.\d+)?%)?)",
        content,
        flags=re.IGNORECASE
    )

    annual_fee = None

    if re.search(
        r"\bNo annual fee\b",
        content,
        flags=re.IGNORECASE
    ):
        annual_fee = "$0"

    else:

        fee_match = re.search(
            r"(\$\s*\d[\d,]*(?:\.\d+)?)"
            r"\s+annual fee",
            content,
            flags=re.IGNORECASE
        )

        if fee_match:
            annual_fee = fee_match.group(1)

    return {
        "annual_fee": annual_fee,

        "variable_apr": (
            apr_match.group(1)
            if apr_match else None
        ),

        "percentages": list(
            dict.fromkeys(percentages)
        ),

        "monetary_amounts": list(
            dict.fromkeys(monetary_amounts)
        )
    }
def load_product_records():

    text = RENDERED_FILE.read_text(
        encoding="utf-8"
    )

    blocks = extract_product_blocks(text)

    records = {}

    for block in blocks:

        card_name = extract_product_name(block)

        if not card_name:
            continue

        name_key = card_name.lower()

        content = re.sub(
            r"\bShow More\b|\bShow Less\b",
            "",
            block,
            flags=re.IGNORECASE
        )

        content = re.sub(
            r"\s+",
            " ",
            content
        ).strip()

        financial = extract_financial_details(
            content
        )

        record = {
            "record_type": "product",

            "card_name": card_name,

            "category": identify_product_category(
                card_name
            ),

            "annual_fee": financial["annual_fee"],

            "variable_apr": financial["variable_apr"],

            "percentages": financial["percentages"],

            "monetary_amounts": financial[
                "monetary_amounts"
            ],

            "content": content,

            "source_url": SOURCE_URL,

            "product_url": None
        }

        if name_key not in records:

            records[name_key] = record

        elif (
            content != records[name_key]["content"]
        ):

            print(
                "Different duplicate found:",
                card_name
            )

            existing = records[name_key]

            if content not in existing["content"]:

                existing["content"] += (
                    "\n\n" + content
                )

                existing.update(
                    extract_financial_details(
                        existing["content"]
                    )
                )

    return list(records.values())
def main():

    print("Starting data preprocessing...\n")

    category_records = load_category_records()

    product_records = load_product_records()

    all_records = (
        category_records + product_records
    )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_records,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Preprocessing completed!")

    print(
        "Category records:",
        len(category_records)
    )

    print(
        "Individual product records:",
        len(product_records)
    )

    print(
        "Total records:",
        len(all_records)
    )

    print("\nExtracted credit cards:\n")

    for index, record in enumerate(
        product_records,
        start=1
    ):

        print(
            f"{index}. {record['card_name']}"
        )

        print(
            f"   APR: {record['variable_apr']}"
        )
        print(
    f"   Annual Fee: {record['annual_fee']}"
)

    print(f"\nSaved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()