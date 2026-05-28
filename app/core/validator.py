from app.utils.logger import get_logger

logger = get_logger(__name__)


def validate_response(response: str) -> str:
    """
    Checks the generated response against security policies to prevent
    leakage of sensitive information such as API keys, secrets, or passwords.
    """
    sensitive_words = [
        "password",
        "api key",
        "secret"
    ]

    response_lower = response.lower()
    for word in sensitive_words:
        if word in response_lower:
            logger.warning(f"Data Leak Guardrail Triggered: Found sensitive word '{word}' in response.")
            return "Sensitive information removed."

    return response
