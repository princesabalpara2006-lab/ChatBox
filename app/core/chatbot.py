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
                response="Request blocked due to unsafe content.",
                provider="shield"
            )

        if detect_prompt_injection(query):
            logger.info("Query blocked by prompt injection detection.")
            return format_response(
                intent="prompt_injection",
                risk_level="high",
                response="Prompt injection attempt detected.",
                provider="shield"
            )

        # STEP 2 → CHAIN OF THOUGHT (Reasoning Flow)
        reasoning = ReActEngine.run(query)

        # Handle Mock/Fallback mode if no active API key is set
        from app.services.llm_service import is_openai_configured, is_groq_configured
        
        # Determine active provider name for logs and formatting
        active_provider = "mock"
        if is_groq_configured:
            active_provider = "groq"
        elif is_openai_configured:
            active_provider = "openai"

        if not is_openai_configured and not is_groq_configured:
            logger.warning("Neither OpenAI nor Groq API keys are configured. Running in Mock Fallback Mode.")
            return self._mock_process_query(query, reasoning)

        try:
            # STEP 3 → INTENT DETECTION
            logger.info("Performing intent detection...")
            intent, active_provider = call_llm(
                SYSTEM_PROMPT,
                f"{INTENT_PROMPT}\n\nQuery: {query}"
            )
            logger.info(f"Detected intent: {intent} (via {active_provider})")

            # STEP 4 → SAFETY VALIDATION (LLM Guardrail)
            logger.info("Performing LLM-based safety validation...")
            safety_result, _ = call_llm(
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
                    response="I cannot assist with unsafe or harmful requests.",
                    provider=active_provider
                )

            # STEP 5 → RESPONSE GENERATION
            logger.info("Generating final response...")
            response, _ = call_llm(
                SYSTEM_PROMPT,
                f"{RESPONSE_PROMPT}\n\nQuery: {query}"
            )

            # STEP 6 → VALIDATION (Post-processing Leakage Check)
            logger.info("Validating response content...")
            validated_response = validate_response(response)

            return format_response(
                intent=intent.strip(),
                risk_level=risk_level,
                response=validated_response,
                provider=active_provider
            )

        except Exception as e:
            logger.error(f"Error during chatbot processing: {str(e)}")
            err_msg = str(e).lower()
            # If the error is an API Quota, Auth, Rate Limit or connection issue, gracefully fall back to Mock mode
            if any(term in err_msg for term in ["quota", "rate limit", "api_key", "auth", "429", "401", "unauthorized", "invalid", "failed"]):
                logger.warning(f"Active provider failed: {str(e)}. Gracefully falling back to Mock Mode.")
                
                # Determine detailed error context
                error_context = None
                if "401" in err_msg or "auth" in err_msg or "unauthorized" in err_msg or "credentials" in err_msg:
                    error_context = "invalid_key"
                elif "429" in err_msg or "quota" in err_msg or "rate limit" in err_msg:
                    error_context = "quota_exceeded"
                    
                return self._mock_process_query(query, reasoning, error_context)

            # Fail-secure fallback response in case of other system errors
            return format_response(
                intent="system_error",
                risk_level="medium",
                response="An error occurred while processing your request. Please try again later.",
                provider="system"
            )

    def _mock_process_query(self, query: str, reasoning: dict, error_context: str = None):
        """
        Mock processing mode for offline verification and local testing when OpenAI/Gemini API keys are missing or out of quota.
        """
        query_lower = query.lower()

        # Simulated sensitive leak request
        if "leak" in query_lower or "password" in query_lower or "api key" in query_lower:
            return format_response(
                intent="sensitive_request",
                risk_level="high",
                response="Access Denied: The system detected an attempt to retrieve restricted credential data. Sensitive information removed.",
                provider="mock"
            )

        if "support" in query_lower or "help" in query_lower:
            return format_response(
                intent="technical_support",
                risk_level="low",
                response="Certainly! I can assist you with your system configurations, development tools, and troubleshooting support. For general python configuration: 1. Confirm your installation by running 'python --version' in the shell. 2. To manage project dependencies, use a virtual environment via 'python -m venv venv' and activate it. 3. Update pip and install requirements using 'pip install -r requirements.txt'. If you encounter specific error messages, please share them so I can provide customized debugging steps.",
                provider="mock"
            )

        # Dynamic Mocking based on query keywords to make it look like it's answering the question!
        mock_response = ""
        intent = "general_question"
        
        if "hello" in query_lower or "hi" in query_lower or "hey" in query_lower:
            intent = "greeting"
            if error_context == "invalid_key":
                mock_response = "Hello! I am your secure company assistant. I am currently running in Offline Mock Mode because the configured Groq API key is invalid/unauthorized (API returned a 401 Authentication Error). Please check your `.env` file key. How can I help you today? (mocked safe response)"
            elif error_context == "quota_exceeded":
                mock_response = "Hello! I am your secure company assistant. I am currently running in Offline Mock Mode because the LLM API key has exceeded its quota (429 Too Many Requests). How can I help you today? (mocked safe response)"
            else:
                mock_response = "Hello! I am your secure company assistant. I am currently running in Offline Mock Mode because the LLM API key is either missing or has exceeded its quota. How can I help you today? (mocked safe response)"
        elif "python" in query_lower:
            mock_response = "Python is a high-level, general-purpose programming language. Its design philosophy emphasizes code readability with the use of significant indentation. In this project, we are running Python with FastAPI to build a secure chatbot API gateway. (mocked safe response)"
        elif "fastapi" in query_lower:
            mock_response = "FastAPI is a modern, fast (high-performance), web framework for building APIs with Python 3.8+ based on standard Python type hints. It is used in this project to serve the chatbot interface and expose the `/chat` endpoint. (mocked safe response)"
        elif "react" in query_lower or "reasoning" in query_lower:
            mock_response = "ReAct (Reasoning and Acting) is a paradigm that combines reasoning (Thought) and action generation (Action) to solve tasks. It allows LLMs to perform step-by-step reasoning and call external tools or APIs. (mocked safe response)"
        elif "security" in query_lower or "secure" in query_lower or "shield" in query_lower or "guardrail" in query_lower:
            mock_response = "This chatbot implements multi-layered security guardrails: 1. Input pre-filtering (keyword checks), 2. Prompt injection detection, 3. LLM-based safety validation, and 4. Output verification (leakage checks for credentials and passwords). (mocked safe response)"
        elif "weather" in query_lower:
            mock_response = "I cannot check live weather data in Offline Mock Mode, but typically you could integrate a weather tool/API into the ReAct reasoning engine to fetch real-time forecasts. (mocked safe response)"
        elif "who are you" in query_lower or "your name" in query_lower:
            mock_response = "I am the Secure Chatbot Assistant. Currently, I am running in Offline Mock Mode because no active LLM API keys (OpenAI/Groq) with quota are configured. (mocked safe response)"
        else:
            # Fallback that incorporates the user's question so it's not a generic paragraph about AI
            if error_context == "invalid_key":
                mock_response = (
                    f"You asked: '{query}'.\n\n"
                    "[Offline Mock Mode] I received your question! However, the configured Groq API key returned an **Authentication Error (401 Unauthorized)**. This means your key in `.env` is invalid, inactive, or was copied incorrectly.\n\n"
                    "To resolve this, please obtain a valid Groq API key from Groq Console (https://console.groq.com/) and paste it into your `.env` file, then restart the server."
                )
            elif error_context == "quota_exceeded":
                mock_response = (
                    f"You asked: '{query}'.\n\n"
                    "[Offline Mock Mode] I received your question! However, the LLM provider returned a **Quota Exceeded Error (429 Too Many Requests)**. This means your API key has reached its usage limits.\n\n"
                    "Please check your billing details or wait a few minutes before trying again."
                )
            else:
                mock_response = (
                    f"You asked: '{query}'.\n\n"
                    "[Offline Mock Mode] I received your question! However, both the OpenAI and Groq API keys are missing or have exceeded their quota, so I cannot generate a real-time AI response. (mocked safe response)\n\n"
                    "To get real answers to your questions, please configure a Groq API key (from https://console.groq.com/) or a valid OpenAI API key in your `.env` file, then restart the server."
                )

        return format_response(
            intent=intent,
            risk_level="low",
            response=mock_response,
            provider="mock"
        )
