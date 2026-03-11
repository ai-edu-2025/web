# Issue #28: Adaptive quiz session endpoint

**GitHub**: https://github.com/ai-edu-2025/web/issues/28
**Agent**: ⚙️ Backend Dev
**Status**: 🔄 in-progress
**Started**: 2026-03-09 17:08

---

## 🧠 Solution Approach (思路)

### Algorithm
1. Fetch all single_choice/multi_choice questions for topic
2. If user_id given: load their Submission history for those questions
3. Compute per-tag accuracy: {tag → (correct, total)}
4. For each question, weight = average of its tags' weights
   - tag weight = 1 + (1 - accuracy) * 3  → range [1, 4]
   - unknown tag (no history) → weight 2.0
   - no history at all → weight 1.0 (uniform)
5. Weighted sample WITHOUT replacement:
   - Draw one question at a time using random.choices(remaining, weights)
   - Remove drawn question from pool, recompute remaining weights
   - Stop when limit reached or pool exhausted

### Files
- `backend/routers/quiz.py` — add GET /{topic}/session route
- `backend/schemas.py` — SessionResponse (list[QuestionDetail])
- `backend/tests/test_session.py` — new test file

### Edge cases
- Pool < limit → return all (no padding)
- All tags unknown → weight 2.0 each (slight bias toward trying new things)
- user_id given but no submissions → uniform (weight 1.0)
