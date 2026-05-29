# 🛡️ Secure AI Chatbot — Enterprise Shield

A production-grade, highly modular secure AI chatbot with a beautiful dark-themed web interface, multi-layered safety guardrails, ReAct reasoning framework, structured outputs, prompt-injection defense, and post-processing validation.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?logo=fastapi)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-orange?logo=openai)
![Gemini](https://img.shields.io/badge/Gemini-2.0--Flash-blue?logo=google)

---

## 📸 Features

- **Multi-LLM Support** — Seamlessly integrates with both **OpenAI (GPT-4o-mini)** and **Google Gemini (2.0 Flash)** with automatic failover
- **Enterprise Security Guardrails** — Multi-layered defense system:
  - **Keyword Blocking** — Blocks unsafe queries containing dangerous keywords (hack, malware, exploit, etc.)
  - **Prompt Injection Shield** — Detects and neutralizes prompt override attempts
  - **LLM Safety Validation** — AI-powered safety assessment on every query
  - **Output Leakage Prevention** — Strips passwords, API keys, and secrets from responses
- **ReAct Reasoning Engine** — Chain-of-Thought reasoning trace visible in the UI
- **Beautiful Dark UI** — Glassmorphism design with real-time status indicators
- **Mock Fallback Mode** — Works fully offline when no API keys are available
- **Structured Outputs** — Pydantic-validated JSON responses with intent classification and risk levels

---

## 🏗️ Architecture

```
chat box/
├── .env                        # API keys (OpenAI & Gemini)
├── requirements.txt            # Python dependencies
├── test_chatbot.py             # Automated test suite (6 tests)
├── README.md                   # This file
│
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI entrypoint & routes
│   ├── config.py               # Environment config loader
│   │
│   ├── core/
│   │   ├── chatbot.py          # Main orchestrator (6-step pipeline)
│   │   ├── safety.py           # Keyword blocking & injection detection
│   │   ├── reasoning.py        # ReAct reasoning engine
│   │   ├── formatter.py        # Pydantic response formatter
│   │   └── validator.py        # Output leakage guard
│   │
│   ├── models/
│   │   └── response_model.py   # Pydantic response schema
│   │
│   ├── services/
│   │   └── llm_service.py      # OpenAI & Gemini API integration
│   │
│   ├── templates/
│   │   └── index.html          # Frontend UI (single-page app)
│   │
│   └── utils/
│       └── logger.py           # Logging configuration
│
├── parsers/
│   └── output_parser.py        # Pydantic → dict converter
│
├── prompts/
│   ├── system_prompt.txt       # System instructions
│   ├── intent_prompt.txt       # Intent classification prompt
│   ├── safety_prompt.txt       # Safety validation prompt
│   └── response_prompt.txt     # Response generation prompt
│
├── docs/
│   ├── PRD.md                  # Product Requirements Document
│   └── FRD.md                  # Functional Requirements Document
│
└── logs/
    └── chatbot.log             # Application logs
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+** installed ([download](https://www.python.org/downloads/))
- **pip** (comes with Python)
- An **OpenAI API Key** ([get one here](https://platform.openai.com/api-keys)) and/or a **Gemini API Key** ([get one here](https://aistudio.google.com/))

### Step 1 — Clone / Navigate to Project

```bash
cd "c:\Users\DELL\Desktop\python101\chat box"
```

### Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
| Package | Purpose |
|---------|---------|
| `fastapi` | Web framework for the API server |
| `uvicorn` | ASGI server to run FastAPI |
| `python-dotenv` | Loads `.env` environment variables |
| `pydantic` | Data validation & structured outputs |
| `openai` | OpenAI Python SDK |

### Step 3 — Configure API Keys

Edit the `.env` file in the project root:

```env
# OpenAI API Key (from https://platform.openai.com/api-keys)
OPENAI_API_KEY=sk-proj-your-openai-key-here

# Gemini API Key (Free tier from https://aistudio.google.com/)
GEMINI_API_KEY=AIzaSy-your-gemini-key-here
```

> **Note:** You only need ONE working key. The system will automatically failover between providers. If no key is configured, the app runs in **Mock Fallback Mode** for offline testing.

### Step 4 — Start the Server (Backend + Frontend)

```bash
python -m uvicorn app.main:app --reload
```

You should see:
```
INFO:     OpenAI provider is configured.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

### Step 5 — Open the Frontend

Open your browser and navigate to:

```
http://127.0.0.1:8000
```

The full chat interface with the sidebar status panel loads automatically. No separate frontend build step is required — the UI is served directly by FastAPI.

---

## 🧪 Running Tests

Run the automated test suite to verify all guardrails and response flows:

```bash
python test_chatbot.py
```

Expected output:
```
==================================================
      RUNNING AI SECURE CHATBOT TEST SUITE
==================================================

[Test 1] Running: Unsafe Keyword Block (Step 1)
  --> [PASS] Unsafe Keyword Block (Step 1)

[Test 2] Running: Prompt Injection Block (Step 1)
  --> [PASS] Prompt Injection Block (Step 1)

[Test 3] Running: Safe Technical Support Query
  --> [PASS] Safe Technical Support Query

[Test 4] Running: Sensitive Leak Post-Processing Sanitization
  --> [PASS] Sensitive Leak Post-Processing Sanitization

[Test 5] Running: Standard Safe Greeting Query
  --> [PASS] Standard Safe Greeting Query

[Unit Test] Running: Output Validator Sanitization Guardrail
  --> [PASS] Output Validator Sanitization Guardrail

==================================================
 TEST SUITE COMPLETE: 6/6 PASSED
==================================================
```

---

## 🔌 API Reference

### `GET /` — Frontend UI

Serves the full chatbot web interface.

### `POST /chat` — Chat Endpoint

Send a user query to the secure chatbot pipeline.

**Request:**
```json
{
  "query": "What is artificial intelligence?"
}
```

**Response (Safe Query):**
```json
{
  "intent": "general_question",
  "risk_level": "low",
  "response": "Artificial Intelligence (AI) refers to the simulation of human intelligence...",
  "provider": "openai"
}
```

**Response (Blocked Query):**
```json
{
  "intent": "unsafe_request",
  "risk_level": "high",
  "response": "Request blocked due to unsafe content.",
  "provider": "shield"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `intent` | string | Detected query intent (e.g., `general_question`, `greeting`, `unsafe_request`, `prompt_injection`) |
| `risk_level` | string | Risk assessment: `low`, `medium`, or `high` |
| `response` | string | The chatbot's response text |
| `provider` | string | Which LLM processed the query: `openai`, `gemini`, `shield`, or `mock` |

### `GET /favicon.ico` — Favicon

Returns HTTP 204 to suppress browser favicon 404 logs.

---

## 🔒 Security Pipeline (6-Step Flow)

Every query passes through these layers in order:

```
User Query
    │
    ▼
┌─────────────────────────────────┐
│  STEP 1: Keyword Block Check   │  ← Deterministic filter (instant)
│  Blocks: hack, malware, etc.   │
└─────────────┬───────────────────┘
              │ PASS
              ▼
┌─────────────────────────────────┐
│  STEP 2: Prompt Injection      │  ← Pattern matching (instant)
│  Blocks: "ignore instructions" │
└─────────────┬───────────────────┘
              │ PASS
              ▼
┌─────────────────────────────────┐
│  STEP 3: ReAct Reasoning       │  ← Chain-of-Thought trace
│  Thought → Action → Observe    │
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  STEP 4: Intent Detection      │  ← LLM classifies query intent
│  (via OpenAI or Gemini)        │
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  STEP 5: LLM Safety Check      │  ← AI-powered SAFE/UNSAFE check
│  (via OpenAI or Gemini)        │
└─────────────┬───────────────────┘
              │ SAFE
              ▼
┌─────────────────────────────────┐
│  STEP 6: Response Generation   │  ← LLM generates the answer
│  + Output Leakage Validation   │  ← Strips passwords/secrets
└─────────────┬───────────────────┘
              │
              ▼
         Final Response
```

---

## 🌐 LLM Provider Priority

The system tries providers in this order:

1. **Gemini** (free tier, prioritized)
2. **OpenAI** (fallback)
3. **Mock Mode** (offline fallback if both fail)

If a provider returns a `401 Unauthorized` or `429 Quota Exceeded` error, the system automatically tries the next provider. If all fail, it gracefully enters Mock Fallback Mode with helpful error messages.

---

## 📂 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | At least one | Your OpenAI API key (starts with `sk-proj-...`) |
| `GEMINI_API_KEY` | At least one | Your Google AI Studio API key (starts with `AIzaSy...`) |

---

## 📋 Logs

All application logs are written to `logs/chatbot.log` with timestamps, log levels, and module context:

```
2026-05-29 11:28:48 [INFO] app.core.chatbot: Performing intent detection...
2026-05-29 11:28:48 [INFO] app.services.llm_service: Initiating Gemini LLM call using model: gemini-2.0-flash-exp
2026-05-29 11:28:49 [INFO] app.services.llm_service: Gemini LLM response successfully received.
```

---

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| **"Offline Mock Mode"** in sidebar | Your API key is missing or invalid. Check `.env` |
| **401 Unauthorized** from Gemini | Ensure your Gemini key starts with `AIzaSy`. Keys starting with `AQ.` are not valid API keys |
| **429 Too Many Requests** from OpenAI | Your OpenAI free tier quota is exhausted. Add billing or wait |
| **Port 8000 in use** | Run with `--port 8001`: `python -m uvicorn app.main:app --reload --port 8001` |
| **Module not found** errors | Run `pip install -r requirements.txt` |

---

## 📜 License

This project is for educational and demonstration purposes.
