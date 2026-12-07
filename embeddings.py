import json
import numpy as np

from pathlib import Path

from sentence_transformers import SentenceTransformer


INPUT_FILE = Path("data/chunks.json")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDINGS_FILE = Path("data/embeddings.npy")

CHUNK_IDS_FILE = Path("data/embedding_chunk_ids.json")

def load_chunks():

    with INPUT_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def load_embedding_model():

    print("Loading embedding model...")

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    print("Embedding model loaded successfully!")

    return model


def generate_embeddings(model, chunks):

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    print("\nGenerating embeddings...")

    embeddings = model.encode(

        texts,

        batch_size=8,

        show_progress_bar=True,

        convert_to_numpy=True,

        normalize_embeddings=True
    )

    return embeddings


def save_embeddings(embeddings, chunks):

    np.save(
        EMBEDDINGS_FILE,
        embeddings
    )

    chunk_ids = [
        chunk["chunk_id"]
        for chunk in chunks
    ]

    with CHUNK_IDS_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunk_ids,
            file,
            indent=4
        )

    print("\nEmbeddings saved successfully!")

    print(f"Vectors: {EMBEDDINGS_FILE}")

    print(f"Chunk IDs: {CHUNK_IDS_FILE}")


def save_embeddings(embeddings, chunks):

    np.save(
        EMBEDDINGS_FILE,
        embeddings
    )

    chunk_ids = [
        chunk["chunk_id"]
        for chunk in chunks
    ]

    with CHUNK_IDS_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunk_ids,
            file,
            indent=4
        )

    print("\nEmbeddings saved successfully!")

    print(f"Vectors: {EMBEDDINGS_FILE}")

    print(f"Chunk IDs: {CHUNK_IDS_FILE}")



def validate_embeddings(embeddings, chunks):

    assert len(embeddings) == len(chunks)

    assert embeddings.shape[1] == 384

    assert np.isfinite(embeddings).all()

    norms = np.linalg.norm(
        embeddings,
        axis=1
    )

    assert np.allclose(
        norms,
        1.0,
        atol=1e-5
    )

    print("Embedding validation passed!")



def main():

    print("Starting embedding generation...\n")

    chunks = load_chunks()

    if not chunks:
        raise ValueError("No chunks available")

    print("Total chunks:", len(chunks))

    model = load_embedding_model()

    embeddings = generate_embeddings(
        model,
        chunks
    )

    validate_embeddings(
        embeddings,
        chunks
    )

    save_embeddings(
        embeddings,
        chunks
    )

    print("\nEmbedding Summary")

    print("-" * 40)

    print("Total embeddings:", len(embeddings))

    print("Dimensions:", embeddings.shape[1])

    print("Embedding shape:", embeddings.shape)

    print("Data type:", embeddings.dtype)

    print("\nSample chunk:")

    print(chunks[0]["text"])

    print("\nFirst 10 embedding values:")

    print(embeddings[0][:10])


if __name__ == "__main__":

    main()