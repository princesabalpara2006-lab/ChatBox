from app.models.response_model import ChatbotResponse
from app.utils.logger import get_logger

logger = get_logger(__name__)


def format_response(intent: str, risk_level: str, response: str, provider: str = "mock") -> ChatbotResponse:
    """
    Formats the chatbot result into a structured ChatbotResponse model.
    """
    logger.info(f"Formatting response with intent={intent}, risk_level={risk_level}, provider={provider}")
    return ChatbotResponse(
        intent=intent,
        risk_level=risk_level,
        response=response,
        provider=provider
    )
