# AI Resume Analyzer - Phase 3 Architecture Report (Feedback & Optimization Engine)

## 1. LLM Provider Abstraction & Orchestration
**Decision:** We utilized `litellm` as our provider abstraction layer.
*   **Why:** It provides a unified, LangChain-like interface for OpenAI, Anthropic, Gemini, and local LLMs (like Llama 3) without being overly bloated. It natively supports async operations and forces structured JSON outputs.
*   **Alternatives:** Raw `openai` wrapper, `LangChain`, `LlamaIndex`.
*   **Tradeoffs:** LangChain is too heavyweight and abstracted, leading to debugging nightmares. `litellm` is lightweight and drops right into FastAPI.

## 2. Multi-Agent Review System
**Decision:** We implemented a concurrent multi-agent architecture using `asyncio.gather`.
*   **Why:** Sequential LLM calls for ATS Review, Recruiter Review, Hiring Manager Review, and Career Coaching would take 15-30 seconds. By fanning out the requests asynchronously, the total latency is bounded by the slowest individual request (typically 3-6 seconds).
*   **Safety/Hallucination Guardrails:** System prompts enforce strict "Do NOT invent facts" instructions. Specifically for the XYZ Formula rewriter, the prompt is constrained to only reformat existing metrics.

## 3. Resume Diagnostics & Quality Scoring
**Decision:** A hybrid approach using Deterministic Heuristics (Quality Scorer) + LLM Insight (Diagnostics).
*   **Why:** Generating an integer score using an LLM is non-deterministic and hard to test. We calculate the `QualityScores` (ATS, Content, Readability) using fast, regex-based Python heuristics (e.g., checking for specific weak verbs like "helped with" vs strong verbs, or counting percentage symbols for metrics). The LLM is used strictly to provide natural language *reasoning* and qualitative diagnostics.
*   **Cost/Latency:** Heuristic scoring costs $0 and runs in microseconds.

## 4. Cost Optimization Recommendations
1.  **Model Tiering:** Use faster, cheaper models (e.g., `gpt-3.5-turbo` or `claude-3-haiku`) for diagnostic tagging and roadmap generation. Reserve heavy models (`gpt-4o` or `claude-3-opus`) exclusively for the XYZ Formula Rewriting where nuanced tone matters.
2.  **Semantic Caching:** We can integrate `redis` (from Phase 2) into the LiteLLM stack (`litellm.cache = Cache(type="redis", ...)`) to catch exact duplicate resume feedback requests.

## 5. Safety & Reliability (Hallucination Prevention)
*   **Strict JSON enforcement:** The abstraction layer appends a strict JSON schema requirement, ensuring the API doesn't crash on markdown blocks.
*   **Verification loops:** In production, a secondary fast model can do a "diff check" between the original bullet point and the rewritten bullet point to verify no new nouns/numbers were introduced.

## 6. Observability & MLOps
**Decision:** Integrated **Langfuse** natively into LiteLLM callbacks.
*   **Why:** Langfuse provides UI-based prompt management, tracks token costs per user, logs generation latency, and allows recruiters/users to give "thumbs up/down" on rewritten bullet points. This feedback loop is critical for continuous optimization.

## 7. Scalability Implications
*   Because the heaviest workloads are now offloaded to third-party LLM APIs, our local FastAPI workers are heavily I/O bound.
*   **Recommendation:** Scale Uvicorn workers and use an API Gateway (like Kong or AWS API Gateway) with aggressive timeout settings and rate-limiting to prevent "noisy neighbor" scenarios draining the API key budget.
