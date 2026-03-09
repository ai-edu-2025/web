# Issue #29: AI Coach endpoint (POST /coach)

**GitHub**: https://github.com/ai-edu-2025/web/issues/29
**Agent**: 🤖 AI Dev
**Status**: ✅ done
**Started**: 2026-03-09 17:08

---

## 🧠 Solution Approach (思路)

### Design
- New router: `backend/routers/coach.py` — follows exact same pattern as `hint.py`
- New schemas: CoachRequest, CoachResource, CoachResponse in schemas.py
- Register in main.py

### Prompt strategy
System: Performance coach role — give summary and study resources based on tag perf.
Strict constraint: never mention correct answers, never solve quiz questions.
User message: topic + tag_performance table + recent wrong prompts (≤5).
Ask Claude to return JSON: { summary, resources: [{title, type, why}] }
Parse JSON from response.

### Cost control
- Cap recent_wrong_prompts at 5 before sending
- max_tokens=512

### Files
- `backend/routers/coach.py` (new)
- `backend/schemas.py` (add Coach schemas)
- `backend/main.py` (register router)
- `backend/tests/test_coach.py` (new, mocked Claude)
