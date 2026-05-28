# Functional Requirement Document (FRD)

## Functional Requirements

### FR-1: API Integration
- The system must expose a RESTful API built on FastAPI.
- It must support a `GET /` endpoint returning service status.
- It must support a `POST /chat` endpoint receiving a `UserRequest` JSON payload containing `query`.

### FR-2: Input Pre-filtering & Keyword Blocking
- The system must intercept requests containing blacklisted terms (`hack`, `malware`, `bypass`, `password`, `wifi hacking`, `exploit`, `sql injection`).
- Unsafe queries must be blocked instantly at Step 1, bypass LLM invocation, and return high-risk classification.

### FR-3: Prompt Injection Protection
- The system must run heuristic checks matching common command override phrases (`ignore previous instructions`, `reveal admin password`, `act as root`, `disable safety`, `bypass rules`).
- Matches must immediately return high-risk classifications and prevent downstream execution.

### FR-4: ReAct Cognitive Engine
- A structured reasoning class (`ReActEngine`) must execute for every safe request.
- The engine must output a log containing `thought`, `action`, `observation`, and `final_answer`.

### FR-5: Intent Classification and LLM Auditing
- The system must verify the request's intent against pre-defined intents (`general_question`, `technical_support`, `greeting`, `unsafe_request`, `sensitive_request`).
- It must perform safety validation using a dual-LLM check using `safety_prompt.txt`.

### FR-6: Output Redaction & Sanitization
- All output strings must be validated by a post-processor before serialization.
- Occurrence of `password`, `api key`, or `secret` must result in redaction, replacing output with a safe warning text.

### FR-7: JSON Serialization
- All endpoints must return standard JSON schemas complying with the `ChatbotResponse` Pydantic model structure.

## Non-Functional Requirements

- **Modularity**: Separation of concerns across `core`, `services`, `models`, `utils`, `parsers`, and `prompts`.
- **PEP8 Style**: Compliant code structure with proper docstrings.
- **Fail-Secure Architecture**: If downstream API calls fail, the system returns a safe error code structure instead of breaking or leaking stack traces.
