# Todo List — 2026-03-08

## 🔴 Critical / High

- [x] **[project-status]** Run full project status review — bootstrap 4 leadership agents *(effort: S)* — ✅ 2026-03-08
  - Created: project-manager.md, product-manager.md, architect.md, qa-leader.md
  - Synced all 9 agents to .claude/agents/

- [x] **[p0-fixes]** Close GitHub #12, #13 (home page + topic page done but open) *(effort: XS)* — ✅ 2026-03-08

- [x] **[p0-security]** Verify backend/.env never committed to git history *(effort: XS)* — ✅ 2026-03-08
  - Result: clean — no .env in git history

- [x] **[gh-6-judge0]** Self-hosted Judge0 config (Apple Silicon platform fix) *(effort: XS)* — ✅ 2026-03-08
  - Source: github#6

- [x] **[gh-7-quiz]** Quiz endpoints: GET /quiz/{topic}, GET /quiz/{topic}/{id}, POST .../submit *(effort: M)* — ✅ 2026-03-08
  - Source: github#7
  - correct_answers excluded from all GET responses (security rule enforced in Pydantic schemas)

- [x] **[gh-8-code]** Code judge endpoints: GET /code/{topic}/{id}, POST .../submit *(effort: M)* — ✅ 2026-03-08
  - Source: github#8
  - Hidden test cases excluded from GET response

- [x] **[gh-9-judge0-client]** Judge0 async HTTP client with polling *(effort: S)* — ✅ 2026-03-08
  - Source: github#9

- [x] **[gh-10-hint]** AI Hint endpoint POST /hint (Claude claude-sonnet-4-6, conceptual only) *(effort: S)* — ✅ 2026-03-08
  - Source: github#10
  - System prompt hardcoded to never return solutions or working code

- [x] **[gh-11-seed]** Seed DB: 14 questions across all 7 topics *(effort: M)* — ✅ 2026-03-08
  - Source: github#11

## 🟡 Medium

- [x] **[arch-cors]** Fix CORS: replace hardcoded localhost:3000 with ALLOWED_ORIGINS env var *(effort: XS)* — ✅ 2026-03-08

- [x] **[tests]** Write quiz endpoint tests incl. security guards (12 tests, all passing) *(effort: M)* — ✅ 2026-03-08
  - Tests: test_list_questions_does_not_expose_correct_answers ✅
  - Tests: test_get_question_does_not_expose_correct_answers ✅

- [x] **[db-up]** Apply migration + seed DB locally, verify backend live *(effort: XS)* — ✅ 2026-03-08

---
*Generated: 2026-03-08 | Total tasks: 13 | Done: 13 | Remaining: 0*
