# Issue #26: Add Java topic + seed Java quiz question

**GitHub**: https://github.com/ai-edu-2025/web/issues/26
**Agent**: ⚙️ Backend Dev
**Status**: 🔄 in-progress
**Started**: 2026-03-09 15:31

---

## Problem Description

The quiz system gates all endpoints by topic via `VALID_TOPICS`. "java" is not in that set,
so all `/quiz/java/...` routes return 404. No Java questions exist in the seed data.
The frontend topic registry (`lib/topics.ts`) also has no Java entry.

## 🧠 Solution Approach (思路)

### Root Cause
Three allowlists need updating in sync: backend router, seed data, frontend topic registry.
The DB schema is already flexible (topic is a plain `String(64)`), so no migration needed.

### Proposed Fix
1. `backend/routers/quiz.py` — add `"java"` to `VALID_TOPICS` set
2. `backend/seed.py` — append 2 Java `single_choice` questions (OOP + concurrency themes)
3. `frontend/lib/topics.ts` — add java entry with slug, title, icon, description

### Files to Modify
- `backend/routers/quiz.py:27` — extend VALID_TOPICS set
- `backend/seed.py` — add question dicts to QUESTIONS list
- `frontend/lib/topics.ts` — add TOPICS entry
- `backend/tests/test_quiz.py` — add java-topic 404 guard test

### Question Content
Q1 (OOP): "Which statement about the Java `equals()` / `hashCode()` contract is correct?"
  - Correct: if a.equals(b) then a.hashCode() == b.hashCode()
  - Distractor: hashCode equality implies equals equality (wrong — collisions exist)

Q2 (Generics): "What is type erasure in Java generics?"
  - Correct: generic type parameters are removed at compile time, replaced with Object/bounds
  - Distractors: runtime type checks, autoboxing, etc.

### Risks / Side Effects
- None — additive only, no existing data modified
- Existing tests unaffected (use "algorithms" topic)

---

## Implementation Checklist

- [x] Design / approach documented
- [ ] backend/routers/quiz.py — add "java"
- [ ] backend/seed.py — add Java questions
- [ ] frontend/lib/topics.ts — add java entry
- [ ] backend/tests/test_quiz.py — add coverage
- [ ] Self-review diff
- [ ] Local commit

---

## Outcome
*Pending...*
