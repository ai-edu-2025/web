# Feature Breakdown — AI-Generated Unlimited Adaptive Quiz
**Date**: 2026-03-09

## Must Have (Sprint 2)

| Feature Slice | User Story | Acceptance Criteria | Effort |
|---|---|---|---|
| Session store + start endpoint | As BE, I need a session registry so ephemeral questions have a home | POST /generate/session/start issues session_id + returns DB seed questions | M |
| Background batch generation | As a learner, I want questions pre-generated so I never wait | trigger-batch fires async Claude job; next returns question or pending | L |
| Ephemeral question grading | As a learner, I want to submit answers to AI questions | POST /generate/session/{id}/submit grades against server-stored correct_answer | S |
| Frontend session machine upgrade | As a learner, I want seamless infinite session | QuizSession polls /next, auto-triggers batch at question #5, shows pending spinner | M |

## Should Have (Sprint 2, if time)
- ADR-003 doc: In-process store trade-off documented
- Graceful batch retry: If Claude returns malformed JSON, retry once silently

## Out of Scope
- Persisting generated questions to DB
- Admin review pipeline
- Redis upgrade (documented in ADR as future path)
