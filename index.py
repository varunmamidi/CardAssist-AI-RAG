import json
import numpy as np
import chromadb

from pathlib import Path


CHUNKS_FILE = Path("data/chunks.json")

EMBEDDINGS_FILE = Path("data/embeddings.npy")

CHUNK_IDS_FILE = Path("data/embedding_chunk_ids.json")

VECTOR_STORE_PATH = Path("vector_store")

COLLECTION_NAME = "credit_cards"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

BATCH_SIZE = 50

def load_data():

    with CHUNKS_FILE.open(
        "r", encoding="utf-8"
    ) as file:

        chunks = json.load(file)

    embeddings = np.load(
        EMBEDDINGS_FILE,
        allow_pickle=False
    )

    with CHUNK_IDS_FILE.open(
        "r", encoding="utf-8"
    ) as file:

        embedding_ids = json.load(file)

    return chunks, embeddings, embedding_ids

def validate_data(chunks, embeddings, embedding_ids):

    chunk_ids = [
        chunk["chunk_id"]
        for chunk in chunks
    ]

    if not chunks:
        raise ValueError("No chunks available")

    if embeddings.shape != (len(chunks), 384):
        raise ValueError("Invalid embedding shape")

    if chunk_ids != embedding_ids:
        raise ValueError(
            "Chunk IDs and embeddings do not match"
        )

    if len(set(chunk_ids)) != len(chunk_ids):
        raise ValueError("Duplicate chunk IDs found")

    if not np.isfinite(embeddings).all():
        raise ValueError("Invalid embedding values")

    print("Data validation passed!")


def create_client():

    VECTOR_STORE_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    client = chromadb.PersistentClient(
        path=str(VECTOR_STORE_PATH)
    )

    print("ChromaDB client initialized!")

    return client

def create_collection(client):

    collection = client.get_or_create_collection(

        name=COLLECTION_NAME,

        embedding_function=None,

        metadata={
            "hnsw:space": "cosine",
            "embedding_model": MODEL_NAME
        }
    )

    print("Collection initialized:", collection.name)

    return collection


def store_embeddings(collection, chunks, embeddings):

    total = len(chunks)

    print("\nStoring embeddings in ChromaDB...")

    for start in range(0, total, BATCH_SIZE):

        end = min(start + BATCH_SIZE, total)

        batch_chunks = chunks[start:end]

        batch_embeddings = embeddings[start:end]

        collection.upsert(

            ids=[
                chunk["chunk_id"]
                for chunk in batch_chunks
            ],

            documents=[
                chunk["text"]
                for chunk in batch_chunks
            ],

            embeddings=batch_embeddings.tolist(),

            metadatas=[
                chunk["metadata"]
                for chunk in batch_chunks
            ]
        )

        print(f"Stored {end}/{total} records")

    # Remove obsolete records from previous indexing runs.
    expected_ids = {
        chunk["chunk_id"]
        for chunk in chunks
    }

    stored_ids = set(collection.get()["ids"])

    obsolete_ids = stored_ids - expected_ids

    if obsolete_ids:
        collection.delete(ids=list(obsolete_ids))

    print("All embeddings stored successfully!")


def verify_collection(collection, expected_count):

    actual_count = collection.count()

    print("\nCollection Summary")

    print("-" * 40)

    print("Collection name:", collection.name)

    print("Expected records:", expected_count)

    print("Stored records:", actual_count)

    if actual_count != expected_count:

        raise ValueError(
            "Collection record count mismatch"
        )

    print("Record count validation passed!")

    sample = collection.peek(limit=1)

    print("\nSample Stored Record:")

    print("ID:", sample["ids"][0])

    print("Document:", sample["documents"][0])

    print("Metadata:", sample["metadatas"][0])

    print(
        "Embedding dimensions:",
        len(sample["embeddings"][0])
    )


def main():

    print("Starting ChromaDB indexing...\n")

    chunks, embeddings, embedding_ids = load_data()

    print("Total chunks:", len(chunks))

    print("Embedding shape:", embeddings.shape)

    validate_data(
        chunks,
        embeddings,
        embedding_ids
    )

    client = create_client()

    collection = create_collection(client)

    store_embeddings(
        collection,
        chunks,
        embeddings
    )

    verify_collection(
        collection,
        len(chunks)
    )

    print("\nIndexing completed successfully!")

    print("Database location:", VECTOR_STORE_PATH)


if __name__ == "__main__":

    main()