from groq import (
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    APITimeoutError,
    BadRequestError,
    NotFoundError,
    InternalServerError
)

from validators import (
    InputValidationError,
    ResponseValidationError
)

def get_error_message(error):

    if isinstance(error, InputValidationError):

        return str(error)

    if isinstance(error, ResponseValidationError):

        return (
            "I could not generate a verified response. "
            "Please try rephrasing your question."
        )

    if isinstance(error, AuthenticationError):

        return (
            "The AI service authentication failed. "
            "Please check the API configuration."
        )

    if isinstance(error, RateLimitError):

        return (
            "The AI service is receiving too many "
            "requests. Please try again later."
        )

    if isinstance(error, APITimeoutError):

        return (
            "The AI service took too long to respond. "
            "Please try again."
        )

    if isinstance(error, APIConnectionError):

        return (
            "Unable to connect to the AI service. "
            "Please check your internet connection."
        )

    if isinstance(error, NotFoundError):

        return (
            "The configured AI model or service "
            "resource is unavailable."
        )

    if isinstance(error, BadRequestError):

        return (
            "The AI service could not process "
            "the request."
        )

    if isinstance(error, InternalServerError):

        return (
            "The AI service is temporarily unavailable. "
            "Please try again later."
        )

    if isinstance(error, FileNotFoundError):

        return (
            "A required application file is missing. "
            "Please check the project setup."
        )

    return (
        "Something went wrong while processing "
        "your request. Please try again."
    )