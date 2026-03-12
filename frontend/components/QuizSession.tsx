"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { AICoachPanel, type TagPerformance } from "./AICoachPanel";
import { SessionHeader } from "./SessionHeader";
import { getUserId } from "@/lib/user";
import { appendHistory } from "@/lib/quizHistory";
import type {
  NextQuestionResponse,
  QuestionDetail,
  SessionStartResponse,
  SubmitResult,
} from "@/lib/types";

// ── Constants ─────────────────────────────────────────────────────────────────

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const POLL_INTERVAL_MS = 2000;
const POLL_MAX_ATTEMPTS = 15; // 30s max

// ── Types ─────────────────────────────────────────────────────────────────────

type SessionPhase = "loading" | "error" | "quiz" | "pending" | "summary";

interface AnsweredQuestion {
  question: QuestionDetail;
  questionKey: string; // session key (DB question id or AI-generated uuid)
  result: SubmitResult | null;
  selectedAnswers: string[];
}

// ── Helpers ───────────────────────────────────────────────────────────────────

function difficultyColor(d: string) {
  if (d === "easy") return "bg-green-50 text-green-700";
  if (d === "medium") return "bg-yellow-50 text-yellow-700";
  return "bg-red-50 text-red-700";
}

function scoreColor(pct: number) {
  if (pct >= 70) return "text-green-600 bg-green-50 border-green-200";
  if (pct >= 40) return "text-yellow-600 bg-yellow-50 border-yellow-200";
  return "text-red-600 bg-red-50 border-red-200";
}

function computeTagPerformance(
  history: AnsweredQuestion[]
): TagPerformance[] {
  const counts = new Map<string, { correct: number; total: number }>();
  for (const { question, result } of history) {
    if (!result) continue;
    for (const tag of question.tags ?? []) {
      const cur = counts.get(tag) ?? { correct: 0, total: 0 };
      counts.set(tag, {
        correct: cur.correct + (result.result === "correct" ? 1 : 0),
        total: cur.total + 1,
      });
    }
  }
  return Array.from(counts.entries()).map(([tag, { correct, total }]) => ({
    tag, correct, total,
  }));
}

// ── Sub-components ────────────────────────────────────────────────────────────

function InlineVerdict({ result }: { result: SubmitResult }) {
  return (
    <div className={`flex items-center gap-2 rounded-xl px-4 py-3 text-sm font-medium ${
      result.result === "correct"
        ? "bg-green-50 border border-green-200 text-green-700"
        : "bg-red-50 border border-red-200 text-red-700"
    }`}>
      <span className="text-lg">{result.result === "correct" ? "✅" : "❌"}</span>
      {result.result === "correct" ? "Correct!" : "Incorrect"}
    </div>
  );
}

function SessionSummary({
  history,
  onRestart,
  onBack,
  onAskCoach,
}: {
  history: AnsweredQuestion[];
  onRestart: () => void;
  onBack: () => void;
  onAskCoach: () => void;
}) {
  const answered = history.filter((h) => h.result !== null);
  const correct = answered.filter((h) => h.result?.result === "correct").length;
  const pct = answered.length > 0 ? Math.round((correct / answered.length) * 100) : 0;
  const tagPerf = computeTagPerformance(history);

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-gray-900">Session Complete</h2>
          <span className={`rounded-xl border px-4 py-1.5 text-2xl font-bold ${scoreColor(pct)}`}>
            {pct}%
          </span>
        </div>
        <div className="flex gap-4 text-center">
          <div className="flex-1 rounded-xl bg-gray-50 py-3">
            <p className="text-2xl font-bold text-gray-900">{correct}/{answered.length}</p>
            <p className="mt-0.5 text-xs text-gray-500">Correct</p>
          </div>
          <div className="flex-1 rounded-xl bg-gray-50 py-3">
            <p className="text-2xl font-bold text-gray-900">{history.length - answered.length}</p>
            <p className="mt-0.5 text-xs text-gray-500">Skipped</p>
          </div>
        </div>
        <button
          onClick={onAskCoach}
          className="w-full rounded-xl bg-purple-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-purple-700 transition-colors"
        >
          ✨ Ask AI Coach for Study Recommendations
        </button>
      </div>

      {/* Per-tag breakdown */}
      {tagPerf.length > 0 && (
        <div className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
          <h3 className="mb-3 text-sm font-semibold text-gray-700">Tag Performance</h3>
          <div className="space-y-2">
            {tagPerf
              .sort((a, b) => a.correct / a.total - b.correct / b.total)
              .map(({ tag, correct: c, total: t }) => {
                const p = Math.round((c / t) * 100);
                return (
                  <div key={tag} className="flex items-center gap-3">
                    <span className="w-32 truncate text-xs text-gray-500">{tag}</span>
                    <div className="flex-1 h-2 rounded-full bg-gray-100">
                      <div
                        className={`h-2 rounded-full ${p >= 70 ? "bg-green-400" : p >= 40 ? "bg-yellow-400" : "bg-red-400"}`}
                        style={{ width: `${p}%` }}
                      />
                    </div>
                    <span className="w-16 text-right text-xs text-gray-500">{c}/{t} ({p}%)</span>
                  </div>
                );
              })}
          </div>
        </div>
      )}

      {/* Per-question review */}
      <div className="space-y-2">
        {history.map((h, i) => (
          <div key={h.questionKey} className="flex items-start gap-3 rounded-xl border border-gray-100 bg-white px-4 py-3 text-sm">
            <span className="mt-0.5 shrink-0 text-base">
              {!h.result ? "⬜" : h.result.result === "correct" ? "✅" : "❌"}
            </span>
            <div className="flex-1 min-w-0">
              <p className="font-medium text-gray-800 truncate">{i + 1}. {h.question.prompt}</p>
              {h.result?.result === "incorrect" && (
                <p className="mt-0.5 text-xs text-gray-400">Correct: {h.result.correct_answers.join(", ")}</p>
              )}
            </div>
            <span className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-medium capitalize ${difficultyColor(h.question.difficulty)}`}>
              {h.question.difficulty}
            </span>
          </div>
        ))}
      </div>

      <div className="flex gap-3">
        <button onClick={onRestart} className="flex-1 rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors">
          New Session
        </button>
        <button onClick={onBack} className="flex-1 rounded-xl bg-blue-600 px-4 py-3 text-sm font-medium text-white hover:bg-blue-700 transition-colors">
          Back to Topic
        </button>
      </div>
    </div>
  );
}

// ── Main component ────────────────────────────────────────────────────────────

export function QuizSession({
  topic,
  backHref,
  mode = "training",
  questionLimit,
}: {
  topic: string;
  backHref: string;
  mode?: "training" | "test";
  questionLimit?: number;
}) {
  const router = useRouter();
  const onBack = useCallback(() => router.push(backHref), [router, backHref]);
  const isTestMode = mode === "test" && questionLimit != null;

  // Session state
  const [phase, setPhase] = useState<SessionPhase>("loading");
  const [loadError, setLoadError] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);

  // Question history (all questions shown so far, in order)
  const [history, setHistory] = useState<AnsweredQuestion[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);

  // For current question interaction
  const [selectedAnswers, setSelectedAnswers] = useState<string[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [verdict, setVerdict] = useState<SubmitResult | null>(null);

  // AI Coach
  const [coachOpen, setCoachOpen] = useState(false);

  // Polling ref for pending state
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const pollAttemptsRef = useRef(0);
  const verdictTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const userId = getUserId();

  // ── Derived state ───────────────────────────────────────────────────────────

  const currentEntry = history[currentIndex] ?? null;
  const currentQuestion = currentEntry?.question ?? null;
  const currentResult = currentEntry?.result ?? null;
  const currentAnswers = currentResult ? (currentEntry?.selectedAnswers ?? []) : selectedAnswers;

  const answeredCount = history.filter((h) => h.result !== null).length;
  const correctCount = history.filter((h) => h.result?.result === "correct").length;

  const tagPerformance = computeTagPerformance(history);
  const recentWrongPrompts = history
    .filter((h) => h.result?.result === "incorrect")
    .slice(0, 5)
    .map((h) => h.question.prompt);

  // ── Batch trigger ───────────────────────────────────────────────────────────

  const triggerBatch = useCallback((sid: string, tp: TagPerformance[], wrongs: string[]) => {
    fetch(`${API}/generate/session/${sid}/trigger-batch`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tag_performance: tp, recent_wrong_prompts: wrongs }),
    }).catch(() => { /* fire-and-forget */ });
  }, []);

  // ── Polling for next AI question ────────────────────────────────────────────

  const stopPolling = useCallback(() => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
    pollAttemptsRef.current = 0;
  }, []);

  const startPolling = useCallback((sid: string) => {
    stopPolling();
    pollAttemptsRef.current = 0;

    pollRef.current = setInterval(async () => {
      pollAttemptsRef.current += 1;
      if (pollAttemptsRef.current > POLL_MAX_ATTEMPTS) {
        stopPolling();
        setLoadError("Could not generate next question. Please finish the session.");
        setPhase("error");
        return;
      }

      try {
        const r = await fetch(`${API}/generate/session/${sid}/next`);
        if (!r.ok) return;
        const data: NextQuestionResponse = await r.json();

        if (data.status === "ok" && data.question && data.question_key) {
          stopPolling();
          setHistory((prev) => [
            ...prev,
            { question: data.question!, questionKey: data.question_key!, result: null, selectedAnswers: [] },
          ]);
          setCurrentIndex((i) => i + 1);
          setSelectedAnswers([]);
          setPhase("quiz");
        }
      } catch { /* retry next tick */ }
    }, POLL_INTERVAL_MS);
  }, [stopPolling]);

  // ── Session load ────────────────────────────────────────────────────────────

  const loadSession = useCallback(() => {
    setPhase("loading");
    setLoadError(null);
    setSessionId(null);
    setHistory([]);
    setCurrentIndex(0);
    setSelectedAnswers([]);
    setVerdict(null);
    setCoachOpen(false);
    stopPolling();

    fetch(`${API}/generate/session/start`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        topic,
        user_id: userId || null,
        seed_limit: questionLimit ?? 10,
      }),
    })
      .then((r) => { if (!r.ok) throw new Error(`${r.status}`); return r.json(); })
      .then((data: SessionStartResponse) => {
        if (data.questions.length === 0) {
          setLoadError("No questions available for this topic yet.");
          setPhase("error");
          return;
        }
        setSessionId(data.session_id);
        const entries: AnsweredQuestion[] = data.questions.map((q) => ({
          question: q,
          questionKey: q.id,
          result: null,
          selectedAnswers: [],
        }));
        setHistory(entries);
        setCurrentIndex(0);
        setPhase("quiz");
      })
      .catch(() => {
        setLoadError("Failed to load session. Please try again.");
        setPhase("error");
      });
  }, [topic, userId, stopPolling, questionLimit]);

  useEffect(() => {
    loadSession();
    return () => {
      stopPolling();
      if (verdictTimerRef.current) clearTimeout(verdictTimerRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [topic, mode, questionLimit]);

  // ── Answer toggling ─────────────────────────────────────────────────────────

  function toggleAnswer(id: string) {
    if (!currentQuestion || currentResult) return;
    if (currentQuestion.type === "single_choice") {
      setSelectedAnswers([id]);
    } else {
      setSelectedAnswers((prev) =>
        prev.includes(id) ? prev.filter((a) => a !== id) : [...prev, id]
      );
    }
  }

  // ── Submit ──────────────────────────────────────────────────────────────────

  async function handleSubmit() {
    if (!currentQuestion || !currentEntry || selectedAnswers.length === 0 || isSubmitting || currentResult) return;
    if (!sessionId) return;
    setIsSubmitting(true);

    try {
      const r = await fetch(`${API}/generate/session/${sessionId}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question_key: currentEntry.questionKey,
          answers: selectedAnswers,
          user_id: userId || null,
        }),
      });
      if (!r.ok) throw new Error(`${r.status}`);
      const res: SubmitResult = await r.json();

      // Update history with result + selected answers
      setHistory((prev) => {
        const next = [...prev];
        next[currentIndex] = { ...next[currentIndex], result: res, selectedAnswers };
        return next;
      });
      setVerdict(res);

      // Persist to client storage for topic page "Your activity"
      appendHistory(topic, {
        prompt: currentQuestion.prompt,
        result: res.result,
        at: new Date().toISOString(),
        difficulty: currentQuestion.difficulty,
        subtopic: currentQuestion.subtopic,
      });

      // Training mode only: after every 5 answered, trigger AI batch for more questions
      if (!isTestMode) {
        const newAnsweredCount = answeredCount + 1;
        if (newAnsweredCount % 5 === 0) {
          triggerBatch(sessionId, tagPerformance, recentWrongPrompts);
        }
      }

      // Test mode: on last question, go to summary after showing verdict
      const isLastQuestion = currentIndex === history.length - 1;
      if (isTestMode && isLastQuestion) {
        verdictTimerRef.current = setTimeout(() => {
          setVerdict(null);
          setPhase("summary");
        }, 1500);
      } else {
        verdictTimerRef.current = setTimeout(() => {
          setVerdict(null);
        }, 1000);
      }
    } catch {
      // leave unanswered
    } finally {
      setIsSubmitting(false);
    }
  }

  // ── Advance to next question ────────────────────────────────────────────────

  function advanceToNext() {
    if (!sessionId) return;
    const nextIndex = currentIndex + 1;

    if (nextIndex < history.length) {
      setCurrentIndex(nextIndex);
      setSelectedAnswers([]);
    } else if (!isTestMode) {
      // Training only: request AI-generated next question
      setPhase("pending");
      startPolling(sessionId);
    }
    // Test mode: no more questions; Next is disabled on last question
  }

  function goTo(index: number) {
    if (verdictTimerRef.current) { clearTimeout(verdictTimerRef.current); verdictTimerRef.current = null; }
    stopPolling();
    setVerdict(null);
    setSelectedAnswers(history[index]?.selectedAnswers ?? []);
    setCurrentIndex(index);
    if (phase === "pending") setPhase("quiz");
  }

  // ── Render ──────────────────────────────────────────────────────────────────

  if (phase === "loading") {
    return (
      <div className="flex items-center justify-center py-20 text-gray-400">
        <svg className="mr-3 h-5 w-5 animate-spin" viewBox="0 0 24 24" fill="none">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
        </svg>
        Loading session…
      </div>
    );
  }

  if (phase === "error") {
    return (
      <div className="space-y-4">
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-6 text-center text-red-600">{loadError}</div>
        <button onClick={loadSession} className="w-full rounded-xl bg-blue-600 px-4 py-3 text-sm font-medium text-white hover:bg-blue-700 transition-colors">Retry</button>
      </div>
    );
  }

  if (phase === "summary") {
    return (
      <>
        <SessionSummary history={history} onRestart={loadSession} onBack={onBack} onAskCoach={() => setCoachOpen(true)} />
        <AICoachPanel isOpen={coachOpen} onClose={() => setCoachOpen(false)} topic={topic} tagPerformance={tagPerformance} recentWrongPrompts={recentWrongPrompts} />
      </>
    );
  }

  if (phase === "pending") {
    return (
      <>
        <SessionHeader
          currentIndex={currentIndex}
          total={history.length}
          correct={correctCount}
          answered={answeredCount}
          onFinish={() => { stopPolling(); setPhase("summary"); }}
          onAskCoach={() => setCoachOpen(true)}
          showTotal={false}
        />
        <div className="flex flex-col items-center justify-center py-20 gap-3 text-gray-400">
          <svg className="h-6 w-6 animate-spin" viewBox="0 0 24 24" fill="none">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
          </svg>
          <span className="text-sm">Preparing next question…</span>
          <button onClick={() => { stopPolling(); setPhase("summary"); }} className="mt-4 text-xs text-gray-400 underline hover:text-gray-600">
            Finish session instead
          </button>
        </div>
        <AICoachPanel isOpen={coachOpen} onClose={() => setCoachOpen(false)} topic={topic} tagPerformance={tagPerformance} recentWrongPrompts={recentWrongPrompts} />
      </>
    );
  }

  if (!currentQuestion) return null;

  return (
    <>
      <SessionHeader
        currentIndex={currentIndex}
        total={Math.max(history.length, currentIndex + 1)}
        correct={correctCount}
        answered={answeredCount}
        onFinish={() => setPhase("summary")}
        onAskCoach={() => setCoachOpen(true)}
        showTotal={isTestMode}
      />

      <div className="space-y-5 pt-4">
        {/* Question card */}
        <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm space-y-5">
          {/* Meta */}
          <div className="flex flex-wrap gap-2">
            <span className="rounded-full bg-gray-100 px-3 py-1 text-xs font-medium text-gray-600">{currentQuestion.subtopic}</span>
            <span className={`rounded-full px-3 py-1 text-xs font-medium capitalize ${difficultyColor(currentQuestion.difficulty)}`}>{currentQuestion.difficulty}</span>
            {currentQuestion.type === "multi_choice" && (
              <span className="rounded-full bg-yellow-50 px-3 py-1 text-xs font-medium text-yellow-700">Select all that apply</span>
            )}
          </div>

          <p className="text-base font-medium text-gray-900 leading-relaxed whitespace-pre-wrap">{currentQuestion.prompt}</p>

          {/* Choices */}
          <div className="space-y-2">
            {currentQuestion.choices.map((choice) => {
              const isSelected = currentAnswers.includes(choice.id);
              const isCorrect = currentResult?.correct_answers.includes(choice.id);
              const submitted = !!currentResult;
              let cls = "border-gray-200 bg-white text-gray-700 hover:bg-gray-50";
              if (submitted && isCorrect) cls = "border-green-400 bg-green-50 text-green-900 font-medium";
              else if (submitted && isSelected && !isCorrect) cls = "border-red-300 bg-red-50 text-red-700";
              else if (!submitted && isSelected) cls = "border-blue-400 bg-blue-50 text-blue-900";

              return (
                <label key={choice.id} className={`flex items-start gap-3 rounded-xl border px-4 py-3 text-sm transition-colors ${cls} ${submitted ? "cursor-default" : "cursor-pointer"}`}>
                  <input
                    type={currentQuestion.type === "single_choice" ? "radio" : "checkbox"}
                    name="quiz-answer"
                    value={choice.id}
                    checked={isSelected}
                    onChange={() => toggleAnswer(choice.id)}
                    disabled={submitted}
                    className="mt-0.5 shrink-0 accent-blue-600"
                  />
                  <span>{choice.text}</span>
                </label>
              );
            })}
          </div>

          {verdict && <InlineVerdict result={verdict} />}

          {currentResult && !verdict && currentResult.explanation && (
            <div className="rounded-lg bg-blue-50 border border-blue-100 px-4 py-3">
              <p className="text-xs font-semibold uppercase tracking-wide text-blue-500 mb-1">Explanation</p>
              <p className="text-sm text-gray-700 leading-relaxed">{currentResult.explanation}</p>
            </div>
          )}

          {!currentResult && (
            <button
              onClick={handleSubmit}
              disabled={selectedAnswers.length === 0 || isSubmitting}
              className="w-full rounded-xl bg-blue-600 px-4 py-3 text-sm font-semibold text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {isSubmitting ? "Submitting…" : "Submit Answer"}
            </button>
          )}
        </div>

        {/* Prev / Next */}
        <div className="flex gap-3">
          <button onClick={() => goTo(currentIndex - 1)} disabled={currentIndex === 0} className="flex-1 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-30 disabled:cursor-not-allowed transition-colors">
            ← Previous
          </button>
          <button onClick={() => goTo(currentIndex + 1)} disabled={currentIndex >= history.length - 1} className="flex-1 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-30 disabled:cursor-not-allowed transition-colors">
            Next →
          </button>
        </div>

        {/* Dot navigator */}
        <div className="flex flex-wrap gap-2 justify-center">
          {history.map((h, i) => {
            let dot = "bg-gray-200 text-gray-600";
            if (h.result?.result === "correct") dot = "bg-green-400 text-white";
            else if (h.result?.result === "incorrect") dot = "bg-red-400 text-white";
            else if (i === currentIndex) dot = "bg-blue-500 text-white";
            return (
              <button key={h.questionKey} onClick={() => goTo(i)} className={`h-7 w-7 rounded-full text-xs font-semibold transition-colors ${dot}`}>
                {i + 1}
              </button>
            );
          })}
          {phase === "quiz" && !isTestMode && history.every((h) => h.result !== null) && (
            <span className="h-7 w-7 rounded-full bg-gray-100 text-xs font-semibold text-gray-400 flex items-center justify-center">+</span>
          )}
        </div>
      </div>

      <AICoachPanel isOpen={coachOpen} onClose={() => setCoachOpen(false)} topic={topic} tagPerformance={tagPerformance} recentWrongPrompts={recentWrongPrompts} />
    </>
  );
}
