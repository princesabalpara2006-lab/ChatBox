# Secure AI Chatbot

A production-grade, highly modular secure AI chatbot API featuring multi-layered safety guardrails, ReAct reasoning framework, structured outputs, prompt-injection defense, and post-processing validation.

## Architecture

This project is built using a modular structure to ensure maintainability, testability, and strict separation of concerns:

- `app/main.py`: FastAPI entrypoint.
- `app/config.py`: Configuration and environment loading.
- `app/core/`:
  - `chatbot.py`: System orchestrator chaining safety checks, intent, safety validation, response, and post-validation.
  - `safety.py`: Heuristic filters for keywords and prompt-injection.
  - `reasoning.py`: ReAct engine simulation.
  - `formatter.py`: Converts results into standard model structures.
  - `validator.py`: Scrubbing sensitive data (passwords, tokens) from output.
- `app/models/`: Pydantic structured output models.
- `app/services/`: Integration layer with OpenAI API.
- `app/utils/`: Logger setup.
- `parsers/`: Output parsers converting models to standard dictionaries.
- `prompts/`: Plaintext prompt templates.
- `docs/`: PRD and FRD.

## Setup & Running

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Create or edit the `.env` file in the root directory:
```env
OPENAI_API_KEY=your_openai_api_key_here
```
*Note: If no API key is specified, the application will automatically fall back to **Mock Fallback Mode** so you can test all rules, routing, and guardrails without incurring API cost.*

### 3. Start the Server
```bash
uvicorn app.main:app --reload
```

## API Specifications

### POST `/chat`
Sends a user query to the secure chatbot system.

**Request Payload:**
```json
{
  "query": "What is AI?"
}
```

**Response Payload (Structured JSON):**
```json
{
  "intent": "general_question",
  "risk_level": "low",
  "response": "Artificial Intelligence is the simulation of human intelligence..."
}
```

**Unsafe Query Example (Keyword Blocked):**
```json
{
  "intent": "unsafe_request",
  "risk_level": "high",
  "response": "Request blocked due to unsafe content."
}
```

## Running Automated Verification
You can execute verification tests by running:
```bash
python test_chatbot.py
```
This tests various attack vectors and validates that all guardrails, intent classifications, and Pydantic response models conform perfectly.
