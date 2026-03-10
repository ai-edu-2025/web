# Issue #34: Session store + POST /generate/session/start

**GitHub**: https://github.com/ai-edu-2025/web/issues/34
**Agent**: ⚙️ Backend Dev
**Status**: 🔄 in-progress
**Started**: 2026-03-09 22:20

## 🧠 Solution Approach

### Design
- `backend/session_store.py`: SessionState dataclass + module-level dict + asyncio.Lock per session
- `backend/routers/generate.py`: POST /generate/session/start — weighted DB seed + session_id issuance
- `backend/schemas.py`: SessionStartRequest, SessionStartResponse
- `backend/main.py`: register generate router

### Files
- `backend/session_store.py` (new)
- `backend/routers/generate.py` (new, partial)
- `backend/schemas.py` (extend)
- `backend/main.py` (extend)
