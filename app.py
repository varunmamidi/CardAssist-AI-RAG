import streamlit as st
import time
from rag_api import safe_ask_question

from validators import (
    validate_question,
    validate_privacy,
    InputValidationError
)

st.set_page_config(
    page_title="CardAssist AI",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)


if "history" not in st.session_state:

    st.session_state.history = []

if "pending_question" not in st.session_state:

    st.session_state.pending_question = None

def reset_conversation():

    st.session_state.history = []

    st.session_state.pending_question = None



with st.sidebar:

    st.title("💳 CardAssist AI")

    st.caption(
        "Intelligent Credit Card Assistant"
    )

    st.button(
        "➕ New Conversation",
        on_click=reset_conversation,
        use_container_width=True
    )

    st.divider()

    st.subheader("Knowledge Base")

    st.metric(
        "Credit Card Products",
        22
    )

    st.metric(
        "Indexed Chunks",
        105
    )

    st.write("**Vector Database:** ChromaDB")

    st.write("**Retrieval:** Semantic Search")

    st.write("**LLM Provider:** Groq Cloud")

    st.divider()

    st.subheader("Example Questions")

    example_questions = [

        "Which credit cards offer cash back?",

        "What is the annual fee of Premium Rewards?",

        "What is the APR of BankAmericard?",

        "Which credit cards are available for students?",

        "Compare Premium Rewards and Premium Rewards Elite."
    ]

    for index, question in enumerate(
        example_questions
    ):

        if st.button(
            question,
            key=f"example_{index}",
            use_container_width=True
        ):

            st.session_state.pending_question = question

    st.divider()

    st.caption(
        "Powered by LangChain, ChromaDB, "
        "Sentence Transformers and Groq."
    )



st.title("💳 CardAssist AI")

st.markdown(
    "### Bank of America Credit Card Assistant"
)

st.caption(
    "Explore credit card rewards, benefits, "
    "annual fees, APR and promotional offers."
)

st.info(
    "Answers are based on indexed Bank of America "
    "website content. Verify current financial "
    "terms on the official website."
)

st.divider()


def display_sources(sources):

    if not sources:
        return

    with st.expander("📚 Retrieved Sources"):

        for index, source in enumerate(
            sources,
            start=1
        ):

            st.markdown(
                f"{index}. [Bank of America]({source})"
            )


if not st.session_state.history:

    with st.chat_message("assistant"):

        st.markdown(
            """
Hello! 👋 I am **CardAssist AI**.

I can help you with:

- Credit card rewards and benefits
- Annual fees and APR
- Cash back offers
- Travel and student credit cards
- Credit card comparisons

How can I assist you today?
"""
        )

for message in st.session_state.history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_sources(
                message.get("sources", [])
            )


question = st.chat_input(
    "Ask about Bank of America credit cards...",
    max_chars=1000
)

if st.session_state.pending_question:

    question = st.session_state.pending_question

    st.session_state.pending_question = None


if question:

    try:

        question = validate_question(question)

        validate_privacy(question)

    except InputValidationError as error:

        st.warning(str(error))

        st.stop()


    # Display user message

    with st.chat_message("user"):

        st.markdown(question)

    # Capture previous conversation

    previous_history = list(
        st.session_state.history
    )

    # Store current user message

    st.session_state.history.append({

        "role": "user",

        "content": question
    })

    # Generate assistant response

    with st.chat_message("assistant"):

        try:

            start_time = time.perf_counter()

            with st.spinner(
                "Searching the knowledge base..."
            ):

                result = safe_ask_question(
                    question,
                    previous_history
                )

            elapsed_time = (
                time.perf_counter() - start_time
            )

            answer = result["answer"]

            sources = result.get("sources", [])

            if result.get("status") == "error":

                st.error(answer)

            else:

                st.markdown(answer)

            display_sources(sources)

            st.caption(
                f"Response time: {elapsed_time:.2f}s"
            )

            with st.expander(
                "🔍 Retrieval Information"
            ):

                st.write(
                    "Status:",
                    result.get("status")
                )

                st.write(
                    "Retrieved chunks:",
                    result.get("retrieved_count", 0)
                )

                if result.get("rewritten_question"):

                    st.write(
                        "Rewritten question:",
                        result["rewritten_question"]
                    )

            # Store assistant response

            st.session_state.history.append({

                "role": "assistant",

                "content": answer,

                "sources": sources
            })

        except Exception:

            error_message = (
                "Sorry, I am unable to process "
                "your request right now. "
                "Please try again later."
            )

            st.error(error_message)

            st.session_state.history.append({

                "role": "assistant",

                "content": error_message,

                "sources": []
            })