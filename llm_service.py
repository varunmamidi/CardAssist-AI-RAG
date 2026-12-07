import os

from functools import lru_cache
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)


load_dotenv()

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

@lru_cache(maxsize=1)
def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing in .env"
        )

    llm = ChatGroq(
        api_key=api_key,
        model=MODEL_NAME,
        temperature=0,
        max_tokens=1024,
        timeout=30,
        max_retries=2
    )

    return llm

def convert_messages(messages):

    langchain_messages = []

    for message in messages:

        role = message["role"]

        content = message["content"]

        if role == "system":

            langchain_messages.append(
                SystemMessage(content=content)
            )

        elif role == "user":

            langchain_messages.append(
                HumanMessage(content=content)
            )

        elif role == "assistant":

            langchain_messages.append(
                AIMessage(content=content)
            )

        else:

            raise ValueError(
                f"Unsupported message role: {role}"
            )

    return langchain_messages


def generate_response(messages):

    llm = get_llm()

    langchain_messages = convert_messages(
        messages
    )

    response = llm.invoke(
        langchain_messages
    )

    answer = response.content

    if not isinstance(answer, str):
        raise ValueError(
            "Unexpected LLM response format"
        )

    if not answer.strip():
        raise ValueError(
            "LLM returned an empty response"
        )

    return answer.strip()


if __name__ == "__main__":

    from retriever import retrieve_documents

    from prompt_builder import build_messages

    question = (
        "What is the annual fee of "
        "the Premium Rewards credit card?"
    )

    try:

        print("Question:", question)

        print("\nRetrieving documents...")

        documents = retrieve_documents(
            question
        )

        print(
            "Retrieved documents:",
            len(documents)
        )

        print("\nBuilding prompt...")

        messages = build_messages(
            question,
            documents
        )

        print("\nGenerating AI response...")

        answer = generate_response(
            messages
        )

        print("\n" + "=" * 60)

        print("AI RESPONSE")

        print("=" * 60)

        print(answer)

    except Exception as error:

        print(
            "Execution failed:",
            type(error).__name__
        )