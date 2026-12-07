import re

from urllib.parse import urlparse


MAX_QUESTION_LENGTH = 1000


class InputValidationError(ValueError):
    pass


class ResponseValidationError(ValueError):
    pass


def validate_question(question):

    if not isinstance(question, str):
        raise InputValidationError(
            "Question must be text."
        )

    question = question.strip()

    if not question:
        raise InputValidationError(
            "Please enter a valid question."
        )

    if len(question) > MAX_QUESTION_LENGTH:
        raise InputValidationError(
            "Question cannot exceed 1000 characters."
        )

    return question

def validate_privacy(question):

    sensitive_patterns = [

        # Possible credit card number
        r"\b(?:\d[ -]?){13,19}\b",

        # Possible US Social Security number
        r"\b\d{3}-\d{2}-\d{4}\b",

        # Explicitly supplied sensitive credentials
        r"\b(?:cvv|pin|password|otp)\s*"
        r"(?:is|:|=)\s*\S+"
    ]

    for pattern in sensitive_patterns:

        if re.search(
            pattern,
            question,
            flags=re.IGNORECASE
        ):

            raise InputValidationError(
                "Please do not share credit card "
                "numbers, passwords, PINs, CVVs "
                "or other sensitive information."
            )


def is_valid_source(source):

    if not isinstance(source, str):
        return False

    try:

        parsed = urlparse(source)

        return (
            parsed.scheme == "https"
            and parsed.hostname == "www.bankofamerica.com"
            and parsed.path.startswith("/credit-cards/")
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )

    except ValueError:

        return False


def validate_response(answer, sources):

    if not isinstance(answer, str):

        raise ResponseValidationError(
            "Invalid response format."
        )

    if not answer.strip():

        raise ResponseValidationError(
            "The AI returned an empty response."
        )

    cited_urls = re.findall(
        r'https?://[^\s<>"\]\)]+',
        answer
    )

    allowed_sources = {
        source
        for source in sources
        if is_valid_source(source)
    }

    for url in cited_urls:

        url = url.rstrip(".,;")

        if url not in allowed_sources:

            raise ResponseValidationError(
                "The AI returned an unverified source."
            )

    return answer.strip()