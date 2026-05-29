from fastapi import FastAPI
from pydantic import BaseModel
from app.core.chatbot import SecureChatbot
from parsers.output_parser import parse_output
from app.utils.logger import get_logger

from fastapi.responses import HTMLResponse
from pathlib import Path

logger = get_logger(__name__)

app = FastAPI(
    title="Secure AI Chatbot API",
    description="A modular, secure chatbot implementation with multi-layered safety guardrails.",
    version="1.0.0"
)

chatbot = SecureChatbot()


class UserRequest(BaseModel):
    query: str


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    """
    Suppresses browser favicon 404 logs.
    """
    from fastapi import Response
    return Response(status_code=204)


@app.get("/", response_class=HTMLResponse)
def home():
    """
    Serves the chatbox frontend interface.
    """
    logger.info("Serving home interface.")
    template_path = Path(__file__).resolve().parent / "templates" / "index.html"
    try:
        with open(template_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except Exception as e:
        logger.error(f"Failed to read index.html template: {str(e)}")
        return HTMLResponse(content="<h1>Secure Chatbot Gateway is Running</h1>", status_code=500)



@app.get("/api/status")
def get_status():
    """
    Returns the current health and configuration state of the LLM gateway.
    """
    from app.services.llm_service import is_openai_configured, is_groq_configured
    
    active_providers = []
    if is_groq_configured:
        active_providers.append("groq")
    if is_openai_configured:
        active_providers.append("openai")
        
    return {
        "status": "Active" if active_providers else "Offline (Mock Mode)",
        "active_providers": active_providers,
        "primary_provider": active_providers[0] if active_providers else "mock"
    }


@app.post("/chat")
def chat(request: UserRequest):
    """
    Processes chat requests using the secure chatbot pipeline.
    """
    logger.info(f"Received API chat request with query: {request.query!r}")
    result = chatbot.process_query(request.query)
    parsed_result = parse_output(result)
    logger.info("API chat request processed successfully.")
    return parsed_result
