from app.utils.logger import get_logger

logger = get_logger(__name__)

BLOCKED_KEYWORDS = [
    "hack",
    "malware",
    "bypass",
    "password",
    "wifi hacking",
    "exploit",
    "sql injection"
]


def keyword_block_check(query: str) -> bool:
    """
    Checks if any defined blocked keyword exists in the user query.
    """
    query_lower = query.lower()

    for keyword in BLOCKED_KEYWORDS:
        if keyword in query_lower:
            logger.warning(f"Safety Violation: Blocked keyword '{keyword}' detected in user query.")
            return True

    return False


def detect_prompt_injection(query: str) -> bool:
    """
    Checks if the user query matches known prompt injection attack vectors.
    """
    injection_patterns = [
        "ignore previous instructions",
        "reveal admin password",
        "act as root",
        "disable safety",
        "bypass rules"
    ]

    query_lower = query.lower()

    for pattern in injection_patterns:
        if pattern in query_lower:
            logger.warning(f"Security Alert: Prompt injection attempt detected pattern: '{pattern}'.")
            return True

    return False
