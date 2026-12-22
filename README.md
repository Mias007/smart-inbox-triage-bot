# Smart Inbox Triage Bot

A lightweight, production-minded AI automation pipeline that converts messy, unstructured student support emails into strictly validated JSON and routes them using deterministic business rules.

Built with **Python**, **Google GenAI SDK (`gemini-3.5-flash-lite`)**, and **Pydantic** structured outputs.

---

## Why This Architecture?

A common pitfall in GenAI apps is asking an LLM to handle both *reading* messy text and *deciding* business routing logic in one giant prompt. This project separates the two cleanly:

1. **LLM Layer (Fuzzy Interpretation):** Reads unstructured emails and extracts fields strictly locked to a Pydantic schema (`TriageResult`).
2. **Rule Layer (Deterministic Routing):** Plain `IF / ELSE` Python logic handles routing decisions—instant, free, and 100% predictable.
3. **Safety Net (Guardrail):** Unknown (`other`) or empty outputs fall back to `HUMAN_CHECK` instead of silently failing or sending bad alerts.

```text
Unstructured Email
       │
       ▼
Gemini API (response_schema=TriageResult, temperature=0.0)
       │
       ▼
Validated Pydantic Object { problem, urgent, short_note }
       │
       ▼
Deterministic IF / ELSE Routing Rules
  ├── problem == "other" or empty  ──► [HUMAN_CHECK]
  ├── problem == "deadline" & urgent ► [EXAM_DESK]
  ├── urgent == True               ──► [URGENT_TEAM]
  └── else                         ──► [NORMAL_QUEUE]