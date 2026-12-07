from pathlib import Path

from functools import lru_cache


PROMPT_FILE = Path("rag_prompt.txt")

@lru_cache(maxsize=1)
def load_system_prompt():

    if not PROMPT_FILE.exists():

        raise FileNotFoundError(
            "rag_prompt.txt not found"
        )

    prompt = PROMPT_FILE.read_text(
        encoding="utf-8"
    ).strip()

    if not prompt:
        raise ValueError(
            "System prompt cannot be empty"
        )

    return prompt

def format_context(documents):

    context_blocks = []

    for index, document in enumerate(
        documents,
        start=1
    ):

        metadata = document["metadata"]

        block = f"""
--- Document {index} ---

Card Name: {metadata.get("card_name", "")}

Category: {metadata.get("category", "")}

Source URL: {metadata.get("source_url", "")}

Content:
{document["text"]}

--- End Document {index} ---
"""

        context_blocks.append(
            block.strip()
        )

    return "\n\n".join(context_blocks)


def build_user_prompt(question, documents):

    context = format_context(documents)

    if not context:
        context = "No relevant information available."

    return f"""
RETRIEVED CONTEXT:

{context}

USER QUESTION:

{question}

Answer the user question using only the
retrieved context and follow all system
instructions.
""".strip()


def build_messages(question, documents):

    system_prompt = load_system_prompt()

    user_prompt = build_user_prompt(
        question,
        documents
    )

    messages = [

        {
            "role": "system",
            "content": system_prompt
        },

        {
            "role": "user",
            "content": user_prompt
        }
    ]

    return messages