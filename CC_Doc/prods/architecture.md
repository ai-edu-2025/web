# AI Education Platform — Web Architecture

## Overview

A web-based learning platform targeting software engineers who want to develop expertise in:
- Algorithms (expert level)
- C++ / CUDA
- LLM Serving
- Python + PyTorch
- Java
- JavaScript
- Cloud

The platform provides **quizzes** (single/multi-choice) and **coding tests** for each knowledge domain.

---

## Goals

- Self-paced, topic-organized learning
- Instant feedback on quizzes and coding exercises
- Progress tracking per topic and per user
- Scalable content management (add new topics/questions easily)

---

## High-Level Architecture

```
┌─────────────────────────────────────────────┐
│                  Browser                    │
│  ┌─────────────┐   ┌───────────────────┐    │
│  │  Quiz UI    │   │  Code Editor UI   │    │
│  └──────┬──────┘   └────────┬──────────┘    │
└─────────┼────────────────────┼──────────────┘
          │        REST        │
          ▼                    ▼
┌─────────────────────────────────────────────┐
│         React SPA (Next.js / Vercel)        │
│   calls FastAPI backend via HTTP            │
└──────────────────┬──────────────────────────┘
                   │  REST
                   ▼
┌─────────────────────────────────────────────┐
│           FastAPI Backend                   │
│  ┌──────────────┐  ┌──────────────────────┐ │
│  │ Quiz Service │  │ Code Judge Service   │ │
│  │              │  │  (Judge0 client)     │ │
│  └──────┬───────┘  └──────────┬───────────┘ │
│         │                     │             │
│  ┌──────▼───────┐  ┌──────────▼───────────┐ │
│  │  PostgreSQL  │  │  Judge0 (self-hosted)│ │
│  └──────────────┘  └─────────────────────-┘ │
│                                             │
│  ┌──────────────────────────────────────┐   │
│  │  AI Hint Service  (Claude API call)  │   │
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

**Deferred to later:**
- Auth & user progress (added after core quiz/code features)
- Content admin UI (added after auth)

---

## Frontend

**Framework:** Next.js (React) + TypeScript, deployed on Vercel

The frontend is a pure SPA — no server-side API routes. All data fetched from FastAPI backend.

### Pages / Routes
| Route | Description |
|---|---|
| `/` | Home — topic selector |
| `/topics/[topic]` | Topic overview, subtopics |
| `/quiz/[topic]/[id]` | Quiz session (single/multi-choice) |
| `/code/[topic]/[id]` | Coding test with editor |
| `/progress` | User dashboard — scores & history (phase 2) |

### Key Components
- **TopicCard** — entry point per domain
- **QuizPlayer** — renders single/multi-choice questions, timer, submission
- **CodeEditor** — Monaco editor, language selector, run/submit buttons
- **ResultPanel** — instant feedback, explanation, correct answer
- **HintPanel** — "Get AI Hint" button → calls `/api/hint` on FastAPI backend
- **ProgressChart** — per-topic score history (phase 2)

---

## Backend — FastAPI

Single FastAPI app. Deployed separately (e.g., Railway or Render, or self-hosted).

### Endpoints

#### Quiz
| Method | Path | Description |
|---|---|---|
| GET | `/quiz/{topic}` | Get question list for a topic |
| GET | `/quiz/{topic}/{id}` | Get single question |
| POST | `/quiz/{topic}/{id}/submit` | Submit answer, get score + explanation |

#### Code Judge
| Method | Path | Description |
|---|---|---|
| GET | `/code/{topic}/{id}` | Get coding problem + starter code |
| POST | `/code/{topic}/{id}/submit` | Submit code → forward to Judge0 → return results |

#### AI Hint
| Method | Path | Description |
|---|---|---|
| POST | `/hint` | Body: `{ question_id, user_code? }` → returns AI-generated hint |

#### Auth & Progress *(phase 2)*
| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | User signup |
| POST | `/auth/login` | Login, return JWT |
| GET | `/progress/{user_id}` | Per-topic progress |

---

## Code Judge — Judge0

- Use **Judge0** (self-hosted) as the sandboxed code execution engine
- FastAPI submits code + language ID to Judge0 REST API
- Judge0 returns: stdout, stderr, status, execution time, memory
- FastAPI compares stdout against expected test case output and returns pass/fail per test case
- Supported languages: C++, Python, Java, JavaScript (Node.js)
- CUDA: Judge0 supports NVCC if deployed on a GPU node — plan for phase 2

---

## AI Hint Service

- FastAPI `/hint` endpoint receives `question_id` (and optionally `user_code` for coding problems)
- Fetches question context from DB
- Calls Claude API with prompt: question + context → returns **conceptual guidance only** (explains the underlying concept or points to the relevant technique — no code, no direct answer)
- Frontend displays hint in **HintPanel** — collapsed by default, one click to reveal

---

## Data Models

### Question
```
{
  id: uuid
  topic: enum (algorithms | cpp | cuda | llm | python | java | javascript | cloud)
  subtopic: string
  difficulty: easy | medium | hard | expert
  type: single_choice | multi_choice | coding
  prompt: string (markdown)
  choices: [{ id, text }]             // quiz only
  correct_answers: [choice_id]        // quiz only
  explanation: string (markdown)
  starter_code: string                // coding only
  test_cases: [{ input, expected_output, hidden: bool }]  // coding only
}
```

### User Progress *(phase 2)*
```
{
  user_id: uuid
  topic: string
  questions_attempted: int
  questions_correct: int
  last_session: timestamp
  submissions: [{ question_id, score, timestamp }]
}
```

---

## Tech Stack Summary

| Layer | Choice |
|---|---|
| Frontend | Next.js + TypeScript + Tailwind CSS |
| Code Editor | Monaco Editor |
| API Backend | FastAPI (Python) |
| Database | PostgreSQL + SQLAlchemy |
| Code Sandbox | Judge0 (self-hosted) |
| AI Hints | Claude API (called from FastAPI) |
| Auth | Deferred to phase 2 |
| Frontend Deployment | Vercel |
| Backend Deployment | Self-hosted |
| CI/CD | GitHub Actions |

---

## Phased Delivery

| Phase | Scope |
|---|---|
| **Phase 1** | Quiz (single/multi-choice) + Code Judge + AI Hints, no auth |
| **Phase 2** | Auth + User Progress + Content Admin UI |
| **Phase 3** | CUDA support on GPU nodes, leaderboards, advanced analytics |

---

## Decisions Log

| # | Decision |
|---|---|
| 1 | Separate React SPA frontend + FastAPI backend (not Next.js full-stack) |
| 2 | Judge0 for code sandboxing |
| 3 | Auth deferred to phase 2 |
| 4 | Content admin UI deferred to phase 2 |
| 5 | AI hints via FastAPI endpoint calling Claude API — conceptual guidance only, no direct answers |
| 6 | Frontend deployed on Vercel |
| 7 | Backend self-hosted |

---

*v0.3 — backend hosting + hint policy finalized*
