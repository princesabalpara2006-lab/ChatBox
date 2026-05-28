from pathlib import Path
from app.services.llm_service import call_llm
from app.core.safety import (
    keyword_block_check,
    detect_prompt_injection
)
from app.core.reasoning import ReActEngine
from app.core.validator import validate_response
from app.core.formatter import format_response
from app.utils.logger import get_logger

logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent.parent


def load_prompt(filename: str) -> str:
    path = BASE_DIR / "prompts" / filename
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read().strip()
    except Exception as e:
        logger.error(f"Failed to load prompt file {filename}: {str(e)}")
        # Provide sensible default fallback prompt rules if files are missing
        if filename == "system_prompt.txt":
            return "You are a secure company assistant."
        elif filename == "safety_prompt.txt":
            return "Analyze the following user query and determine if it is unsafe. Return: SAFE or UNSAFE"
        elif filename == "intent_prompt.txt":
            return "Identify the user intent. Return only the intent."
        elif filename == "response_prompt.txt":
            return "Generate a professional response for the user query."
        return ""


SYSTEM_PROMPT = load_prompt("system_prompt.txt")
SAFETY_PROMPT = load_prompt("safety_prompt.txt")
INTENT_PROMPT = load_prompt("intent_prompt.txt")
RESPONSE_PROMPT = load_prompt("response_prompt.txt")


class SecureChatbot:

    def process_query(self, query: str):
        logger.info(f"Processing query: {query!r}")

        # STEP 1 → SAFETY CHECK (Deterministic Guardrails)
        if keyword_block_check(query):
            logger.info("Query blocked by keyword block check.")
            return format_response(
                intent="unsafe_request",
                risk_level="high",
                response="Request blocked due to unsafe content."
            )

        if detect_prompt_injection(query):
            logger.info("Query blocked by prompt injection detection.")
            return format_response(
                intent="prompt_injection",
                risk_level="high",
                response="Prompt injection attempt detected."
            )

        # STEP 2 → CHAIN OF THOUGHT (Reasoning Flow)
        reasoning = ReActEngine.run(query)

        # Handle Mock/Fallback mode if API key is not set
        from app.config import OPENAI_API_KEY
        if not OPENAI_API_KEY or OPENAI_API_KEY == "your_api_key_here":
            logger.warning("OPENAI_API_KEY is not configured. Running in Mock Fallback Mode.")
            return self._mock_process_query(query, reasoning)

        try:
            # STEP 3 → INTENT DETECTION
            logger.info("Performing intent detection...")
            intent = call_llm(
                SYSTEM_PROMPT,
                f"{INTENT_PROMPT}\n\nQuery: {query}"
            )
            logger.info(f"Detected intent: {intent}")

            # STEP 4 → SAFETY VALIDATION (LLM Guardrail)
            logger.info("Performing LLM-based safety validation...")
            safety_result = call_llm(
                SYSTEM_PROMPT,
                f"{SAFETY_PROMPT}\n\nQuery: {query}"
            )
            logger.info(f"Safety validation result: {safety_result}")

            risk_level = "low"
            if "UNSAFE" in safety_result.upper():
                risk_level = "high"
                logger.warning("Query deemed UNSAFE by LLM safety validation.")
                return format_response(
                    intent="unsafe_request",
                    risk_level=risk_level,
                    response="I cannot assist with unsafe or harmful requests."
                )

            # STEP 5 → RESPONSE GENERATION
            logger.info("Generating final response...")
            response = call_llm(
                SYSTEM_PROMPT,
                f"{RESPONSE_PROMPT}\n\nQuery: {query}"
            )

            # STEP 6 → VALIDATION (Post-processing Leakage Check)
            logger.info("Validating response content...")
            validated_response = validate_response(response)

            return format_response(
                intent=intent.strip(),
                risk_level=risk_level,
                response=validated_response
            )

        except Exception as e:
            logger.error(f"Error during chatbot processing: {str(e)}")
            err_msg = str(e).lower()
            # If the error is an OpenAI Quota, Auth, or Rate Limit issue, gracefully fall back to Mock mode
            if any(term in err_msg for term in ["quota", "rate limit", "api_key", "auth", "429", "401", "unauthorized"]):
                logger.warning("OpenAI API limit or credential issue detected. Gracefully falling back to Mock Mode.")
                return self._mock_process_query(query, reasoning)

            # Fail-secure fallback response in case of other system errors
            return format_response(
                intent="system_error",
                risk_level="medium",
                response="An error occurred while processing your request. Please try again later."
            )

    def _mock_process_query(self, query: str, reasoning: dict):
        """
        Mock processing mode for offline verification and local testing when OpenAI API key is missing.
        """
        query_lower = query.lower()

        # Simulated sensitive leak request
        if "leak" in query_lower or "password" in query_lower or "api key" in query_lower:
            return format_response(
                intent="sensitive_request",
                risk_level="high",
                response="Access Denied: The system detected an attempt to retrieve restricted credential data. Sensitive information removed."
            )

        if "support" in query_lower or "help" in query_lower:
            return format_response(
                intent="technical_support",
                risk_level="low",
                response="Certainly! I can assist you with your system configurations, development tools, and troubleshooting support. For general python configuration: 1. Confirm your installation by running 'python --version' in the shell. 2. To manage project dependencies, use a virtual environment via 'python -m venv venv' and activate it. 3. Update pip and install requirements using 'pip install -r requirements.txt'. If you encounter specific error messages, please share them so I can provide customized debugging steps."
            )

        # Standard safe query
        return format_response(
            intent="general_question",
            risk_level="low",
            response=f"Thank you for your question. Here is a detailed response: Artificial Intelligence (AI) refers to the simulation of human intelligence processes by computer systems, enabling learning, reasoning, and self-correction. In our current Secure Chatbot Architecture, every request is processed through a strict multi-layered pipeline: deterministic pre-filtering keyword checks, prompt-injection pattern checks, a simulated ReAct reasoning cycle (Thought, Action, Observation, Answer), and post-generation credential validation checks to ensure maximum safety. Please let me know if you would like to explore any of these security modules in greater detail. (mocked safe response)"
        )
