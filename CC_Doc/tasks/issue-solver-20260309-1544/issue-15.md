# Issue #15: ResultPanel component

**GitHub**: https://github.com/ai-edu-2025/web/issues/15
**Agent**: 🎨 Frontend Dev
**Status**: 🔄 in-progress
**Started**: 2026-03-09 15:44

---

## Problem Description

After a quiz submission the user needs to see: correct/incorrect verdict, which answer(s)
were correct (highlighted in the choice list), the explanation text, and navigation back.
Currently nothing renders after submit.

## 🧠 Solution Approach (思路)

### Design
Pure display component — receives all data as props from QuizPlayer post-submit.
No API calls, no internal state. Accepts choices[] so it can highlight correct options.

### Props interface
```ts
interface ResultPanelProps {
  result: "correct" | "incorrect"
  score: number
  correctAnswers: string[]       // choice ids e.g. ["b"]
  explanation: string | null
  choices: { id: string; text: string }[]
  onBack: () => void             // "Back to topic" navigation
  onRetry?: () => void           // optional "Try another" reset
}
```

### Visual design
- Large verdict badge: green ✓ for correct, red ✗ for incorrect
- Choice list re-rendered with correct options highlighted in green
- Explanation in a styled blockquote/aside
- Two nav buttons: "Try Another" (reset QuizPlayer) and "Back to Topic"

### Files
- `frontend/components/ResultPanel.tsx` — new component

### Risks
- None — pure render, no side effects

---

## Implementation Checklist
- [x] Approach documented
- [ ] ResultPanel.tsx written
- [ ] Self-review
- [ ] Local commit
