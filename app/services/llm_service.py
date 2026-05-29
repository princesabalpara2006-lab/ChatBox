import json
import urllib.request
import urllib.error
from openai import OpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL_NAME, GROQ_API_KEY, GROQ_MODEL_NAME
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize OpenAI client only if API key is provided, otherwise log a warning
if OPENAI_API_KEY and OPENAI_API_KEY != "your_api_key_here":
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception as e:
        logger.error(f"Failed to initialize OpenAI client: {str(e)}")
        client = None
else:
    client = None

# Initialize Groq client using OpenAI SDK compatibility layer
if GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here":
    try:
        groq_client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )
    except Exception as e:
        logger.error(f"Failed to initialize Groq client: {str(e)}")
        groq_client = None
else:
    groq_client = None

is_openai_configured = client is not None
is_groq_configured = groq_client is not None

if is_openai_configured:
    logger.info("OpenAI provider is configured.")
if is_groq_configured:
    logger.info("Groq provider is configured.")
if not is_openai_configured and not is_groq_configured:
    logger.warning("No LLM provider is configured with a valid API key. App will run in Mock Mode.")


def call_openai(system_prompt: str, user_prompt: str) -> str:
    """
    Calls the OpenAI Chat Completion API.
    """
    logger.info(f"Initiating OpenAI LLM call using model: {OPENAI_MODEL_NAME}")
    if not client:
        raise ValueError("OpenAI client is not configured or failed to initialize.")

    response = client.chat.completions.create(
        model=OPENAI_MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2
    )
    content = response.choices[0].message.content.strip()
    logger.info("OpenAI LLM response successfully received.")
    return content


def call_groq(system_prompt: str, user_prompt: str) -> str:
    """
    Calls the Groq API via the OpenAI SDK wrapper.
    """
    logger.info(f"Initiating Groq LLM call using model: {GROQ_MODEL_NAME}")
    if not groq_client:
        raise ValueError("Groq client is not configured or failed to initialize.")

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2
    )
    content = response.choices[0].message.content.strip()
    logger.info("Groq LLM response successfully received.")
    return content


def call_llm(system_prompt: str, user_prompt: str) -> tuple[str, str]:
    """
    Calls the configured LLM API (Groq or OpenAI) with safety settings.
    Prioritizes Groq because it is fast and active.
    Returns:
        tuple: (response_text, provider_name)
    """
    providers_to_try = []
    
    # PRIORITIZE GROQ FIRST as it is our primary provider now
    if is_groq_configured:
        providers_to_try.append(("groq", call_groq))
    if is_openai_configured:
        providers_to_try.append(("openai", call_openai))
        
    if not providers_to_try:
        raise ValueError("No LLM provider is configured. Please check your .env file.")
        
    last_error = None
    for name, func in providers_to_try:
        try:
            response = func(system_prompt, user_prompt)
            return response, name
        except Exception as e:
            last_error = e
            logger.warning(f"Provider '{name}' call failed: {str(e)}. Checking for fallback provider...")
            
    raise last_error
