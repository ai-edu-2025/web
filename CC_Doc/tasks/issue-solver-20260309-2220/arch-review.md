# Architect Review — #34 #35 #36 #37

## Per-Issue Analysis

### #34 — Session store + POST /generate/session/start
**Feasibility**: ✅ Clear
**Affected files**:
- `backend/session_store.py` (new)
- `backend/routers/generate.py` (new, partial)
- `backend/schemas.py` (extend)
- `backend/main.py` (register router)
**Conflict risk**: ✅ No conflicts
**Recommended agent**: ⚙️ Backend Dev
**Parallelizable**: No (foundation for #35)

### #35 — Background batch gen + GET /next + POST /submit
**Feasibility**: ✅ Clear
**Affected files**:
- `backend/routers/generate.py` (complete)
- `backend/schemas.py` (extend)
**Conflict risk**: ⚠️ Depends on #34 (same generate.py file) — must be sequential
**Recommended agent**: ⚙️ Backend Dev
**Parallelizable**: No (depends on #34)

### #36 — FE QuizSession infinite mode
**Feasibility**: ✅ Clear
**Affected files**:
- `frontend/components/QuizSession.tsx` (modify)
- `frontend/lib/types.ts` (new)
**Conflict risk**: ✅ No conflict with #37
**Recommended agent**: 🎨 Frontend Dev
**Parallelizable**: ✅ Yes (alongside #37, both after #35)

### #37 — QA Tests
**Feasibility**: ✅ Clear
**Affected files**:
- `backend/tests/test_generate.py` (new)
**Conflict risk**: ✅ No conflict with #36
**Recommended agent**: 🧪 QA
**Parallelizable**: ✅ Yes (alongside #36, both after #35)

## Conflict Matrix

|    | #34 | #35 | #36 | #37 |
|----|-----|-----|-----|-----|
| #34 | — | ⚠️ sequential | ✅ | ✅ |
| #35 | ⚠️ | — | ✅ | ✅ |
| #36 | ✅ | ✅ | — | ✅ |
| #37 | ✅ | ✅ | ✅ | — |

**Execution plan**: #34 → #35 → (#36 ‖ #37)
