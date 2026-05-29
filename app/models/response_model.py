from pydantic import BaseModel


class ChatbotResponse(BaseModel):
    intent: str
    risk_level: str
    response: str
    provider: str = "mock"
