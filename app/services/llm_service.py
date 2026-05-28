from openai import OpenAI
from app.config import OPENAI_API_KEY, MODEL_NAME
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize OpenAI client only if API key is provided, otherwise log a warning
if OPENAI_API_KEY and OPENAI_API_KEY != "your_api_key_here":
    client = OpenAI(api_key=OPENAI_API_KEY)
else:
    logger.warning("OPENAI_API_KEY is not configured or contains the default placeholder. LLM calls will fail or use mock fallback.")
    client = None


def call_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Calls the OpenAI Chat Completion API with safety settings.
    Includes robust error handling and logging.
    """
    logger.info(f"Initiating LLM call using model: {MODEL_NAME}")
    logger.debug(f"System prompt: {system_prompt[:100]}...")
    logger.debug(f"User prompt: {user_prompt[:100]}...")

    if not client:
        # Check if we are running in unit test or mock mode
        logger.error("OpenAI client not initialized. Cannot make LLM call.")
        raise ValueError("OpenAI client is not configured. Please set a valid OPENAI_API_KEY.")

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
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
        logger.info("LLM response successfully received.")
        return content
    except Exception as e:
        logger.error(f"Error during OpenAI API call: {str(e)}")
        raise e
