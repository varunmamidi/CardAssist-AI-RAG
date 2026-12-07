import chromadb

from sentence_transformers import SentenceTransformer
from functools import lru_cache


VECTOR_STORE_PATH = "vector_store"

COLLECTION_NAME = "credit_cards"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

TOP_K = 5


@lru_cache(maxsize=1)
def get_embedding_model():

    print("Loading embedding model...")

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    return model


@lru_cache(maxsize=1)
def get_collection():

    client = chromadb.PersistentClient(
        path=VECTOR_STORE_PATH
    )

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )

    return collection


def embed_question(question):

    model = get_embedding_model()

    embedding = model.encode(
        question,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embedding.tolist()

def retrieve_documents(question, top_k=TOP_K):

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty")

    if top_k <= 0:
        raise ValueError("Top K must be positive")

    collection = get_collection()

    total_records = collection.count()

    if total_records == 0:
        return []

    question_embedding = embed_question(
        question
    )

    results = collection.query(

        query_embeddings=[
            question_embedding
        ],

        n_results=min(top_k, total_records),

        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved_documents = []

    for i in range(len(results["ids"][0])):

        distance = float(
            results["distances"][0][i]
        )

        similarity = 1 - distance

        document = {

            "chunk_id": results["ids"][0][i],

            "text": results["documents"][0][i],

            "metadata": results["metadatas"][0][i],

            "distance": round(distance, 4),

            "similarity": round(similarity, 4)
        }

        retrieved_documents.append(document)

    return retrieved_documents

def display_results(question, documents):

    print("\nQuestion:", question)

    print("Retrieved documents:", len(documents))

    for index, document in enumerate(
        documents,
        start=1
    ):

        print("\n" + "=" * 60)

        print("Result:", index)

        print(
            "Chunk ID:",
            document["chunk_id"]
        )

        print(
            "Card:",
            document["metadata"]["card_name"]
        )

        print(
            "Category:",
            document["metadata"]["category"]
        )

        print(
            "Cosine Distance:",
            document["distance"]
        )

        print(
            "Cosine Similarity:",
            document["similarity"]
        )

        print("\nContent:")

        print(document["text"])

        print(
            "\nSource:",
            document["metadata"]["source_url"]
        )

def main():

    print("CardAssist AI - Semantic Retrieval")

    print("Type 'exit' to stop the program.")

    while True:

        question = input(
            "\nEnter your question: "
        ).strip()

        if question.lower() == "exit":
            print("Exiting retrieval system...")
            break

        if not question:
            print("Please enter a valid question.")
            continue

        try:

            documents = retrieve_documents(
                question
            )

            display_results(
                question,
                documents
            )

        except Exception as error:

            print("Retrieval error:", error)

if __name__ == "__main__":

    main()

