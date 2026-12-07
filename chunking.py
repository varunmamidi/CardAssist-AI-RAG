import json
import re

from pathlib import Path

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)


INPUT_FILE = Path("data/cleaned_cards.json")

OUTPUT_FILE = Path("data/chunks.json")

CHUNK_SIZE = 800

CHUNK_OVERLAP = 150

def load_cleaned_data():

    with INPUT_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def prepare_content(record):

    card_name = record.get("card_name", "")

    category = record.get("category", "")

    annual_fee = record.get("annual_fee")

    variable_apr = record.get("variable_apr")

    content = record.get("content", "")

    lines = [
        f"Category: {category}"
    ]

    if annual_fee is not None:
        lines.append(
            f"Annual Fee: {annual_fee}"
        )

    if variable_apr is not None:
        lines.append(
            f"Variable APR: {variable_apr}"
        )

    lines.append(
        f"Details: {content}"
    )

    return "\n".join(lines)

def create_text_splitter():

    return RecursiveCharacterTextSplitter(

        chunk_size=CHUNK_SIZE,

        chunk_overlap=CHUNK_OVERLAP,

        length_function=len,

        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )


def generate_chunks(records):

    splitter = create_text_splitter()

    chunks = []

    for record_index, record in enumerate(
        records,
        start=1
    ):
        if record.get("record_type") != "product":
            continue

        card_name = record.get("card_name", "")

        record_type = record.get("record_type", "")

        content = prepare_content(record)

        if not content.strip():
            continue

        identity = (
            f"Card Name: {card_name}\n"
            f"Record Type: {record_type}\n"
        )

        # Reserve space for the card identity
        # in every chunk.

        available_size = CHUNK_SIZE - len(identity)

        if available_size <= CHUNK_OVERLAP:
            raise ValueError(
                "Card identity is too long"
            )

        product_splitter = RecursiveCharacterTextSplitter(
            chunk_size=available_size,
            chunk_overlap=CHUNK_OVERLAP,
            separators=[
                "\n\n", "\n", ". ", " ", ""
            ]
        )

        text_chunks = product_splitter.split_text(
            content
        )

        seen = set()

        for chunk_index, text in enumerate(
            text_chunks,
            start=1
        ):

            text = text.strip()

            if text in seen:
                continue

            seen.add(text)

            chunk = {

                "chunk_id": (
                    f"record_{record_index}"
                    f"_chunk_{chunk_index}"
                ),

                "text": identity + text,

                "metadata": {

                    "card_name": card_name,

                    "category": record.get(
                        "category", ""
                    ),

                    "record_type": record_type,

                    "source_url": record.get(
                        "source_url", ""
                    ),

                    "chunk_index": chunk_index
                }
            }

            chunks.append(chunk)

    return chunks

def save_chunks(chunks):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunks,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Chunks saved to: {OUTPUT_FILE}")


def validate_chunks(chunks):

    ids = set()

    for chunk in chunks:

        assert chunk["chunk_id"] not in ids

        assert chunk["text"].strip()

        assert chunk["metadata"]["card_name"]

        assert chunk["metadata"]["source_url"]

        assert len(chunk["text"]) <= CHUNK_SIZE

        ids.add(chunk["chunk_id"])

    print("Chunk validation passed!")


def main():

    print("Starting text chunking...\n")

    records = load_cleaned_data()

    print("Total records:", len(records))

    chunks = generate_chunks(records)

    if not chunks:
        raise ValueError("No chunks generated")

    validate_chunks(chunks)

    save_chunks(chunks)

    lengths = [
        len(chunk["text"])
        for chunk in chunks
    ]

    print("\nChunking Summary")

    print("-" * 40)

    print("Total chunks:", len(chunks))

    print("Minimum chunk size:", min(lengths))

    print("Maximum chunk size:", max(lengths))

    print(
        "Average chunk size:",
        round(sum(lengths) / len(lengths), 2)
    )

    print("\nSample Chunk:\n")

    print(
        json.dumps(
            chunks[0],
            indent=4,
            ensure_ascii=False
        )
    )


if __name__ == "__main__":

    main()