"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { AICoachPanel, type TagPerformance } from "./AICoachPanel";
import { SessionHeader } from "./SessionHeader";
import { getUserId } from "@/lib/user";

// ── Types ──────────────────────────────────────────────────────────────────

interface Choice {
  id: string;
  text: string;
}

interface Question {
  id: string;
  topic: string;
  subtopic: string;
  difficulty: string;
  type: "single_choice" | "multi_choice";
  prompt: string;
  choices: Choice[];
  tags: string[];
}

interface SubmitResult {
  result: "correct" | "incorrect";
  score: number;
  correct_answers: string[];
  explanation: string | null;
}

type SessionPhase = "loading" | "error" | "quiz" | "summary";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// ── Helpers ────────────────────────────────────────────────────────────────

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

/** Compute per-tag accuracy from results + question tags. */
function computeTagPerformance(
  questions: Question[],
  results: Map<string, SubmitResult>
): TagPerformance[] {
  const counts: Map<string, { correct: number; total: number }> = new Map();
  for (const q of questions) {
    const r = results.get(q.id);
    if (!r) continue;
    for (const tag of q.tags ?? []) {
      const cur = counts.get(tag) ?? { correct: 0, total: 0 };
      counts.set(tag, {
        correct: cur.correct + (r.result === "correct" ? 1 : 0),
        total: cur.total + 1,
      });
    }
  }
  return Array.from(counts.entries()).map(([tag, { correct, total }]) => ({
    tag,
    correct,
    total,
  }));
}

// ── Sub-components ─────────────────────────────────────────────────────────

function InlineVerdict({ result }: { result: SubmitResult }) {
  return (
    <div
      className={`flex items-center gap-2 rounded-xl px-4 py-3 text-sm font-medium ${
        result.result === "correct"
          ? "bg-green-50 border border-green-200 text-green-700"
          : "bg-red-50 border border-red-200 text-red-700"
      }`}
    >
      <span className="text-lg">{result.result === "correct" ? "✅" : "❌"}</span>
      {result.result === "correct" ? "Correct!" : "Incorrect"}
    </div>
  );
}

function SessionSummary({
  questions,
  results,
  onRestart,
  onBack,
  onAskCoach,
}: {
  questions: Question[];
  results: Map<string, SubmitResult>;
  onRestart: () => void;
  onBack: () => void;
  onAskCoach: () => void;
}) {
  const answered = questions.filter((q) => results.has(q.id));
  const correct = answered.filter((q) => results.get(q.id)?.result === "correct").length;
  const pct = answered.length > 0 ? Math.round((correct / answered.length) * 100) : 0;
  const tagPerf = computeTagPerformance(questions, results);

  return (
    <div className="space-y-6">
      {/* Score card */}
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
            <p className="text-2xl font-bold text-gray-900">{questions.length - answered.length}</p>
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
                        className={`h-2 rounded-full transition-all ${
                          p >= 70 ? "bg-green-400" : p >= 40 ? "bg-yellow-400" : "bg-red-400"
                        }`}
                        style={{ width: `${p}%` }}
                      />
                    </div>
                    <span className="w-16 text-right text-xs text-gray-500">
                      {c}/{t} ({p}%)
                    </span>
                  </div>
                );
              })}
          </div>
        </div>
      )}

      {/* Per-question review */}
      <div className="space-y-2">
        {questions.map((q, i) => {
          const r = results.get(q.id);
          return (
            <div
              key={q.id}
              className="flex items-start gap-3 rounded-xl border border-gray-100 bg-white px-4 py-3 text-sm"
            >
              <span className="mt-0.5 shrink-0 text-base">
                {!r ? "⬜" : r.result === "correct" ? "✅" : "❌"}
              </span>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-gray-800 truncate">
                  {i + 1}. {q.prompt}
                </p>
                {r && r.result === "incorrect" && (
                  <p className="mt-0.5 text-xs text-gray-400">
                    Correct: {r.correct_answers.join(", ")}
                  </p>
                )}
              </div>
              <span
                className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-medium capitalize ${difficultyColor(q.difficulty)}`}
              >
                {q.difficulty}
              </span>
            </div>
          );
        })}
      </div>

      <div className="flex gap-3">
        <button
          onClick={onRestart}
          className="flex-1 rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
        >
          New Session
        </button>
        <button
          onClick={onBack}
          className="flex-1 rounded-xl bg-blue-600 px-4 py-3 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
        >
          Back to Topic
        </button>
      </div>
    </div>
  );
}

// ── Main component ─────────────────────────────────────────────────────────

export function QuizSession({
  topic,
  backHref,
}: {
  topic: string;
  backHref: string;
}) {
  const router = useRouter();
  const onBack = () => router.push(backHref);

  const [phase, setPhase] = useState<SessionPhase>("loading");
  const [loadError, setLoadError] = useState<string | null>(null);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState<Map<string, string[]>>(new Map());
  const [results, setResults] = useState<Map<string, SubmitResult>>(new Map());
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [verdict, setVerdict] = useState<SubmitResult | null>(null);
  const [coachOpen, setCoachOpen] = useState(false);
  const verdictTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const userId = getUserId();

  function loadSession() {
    setPhase("loading");
    setLoadError(null);
    setQuestions([]);
    setCurrentIndex(0);
    setAnswers(new Map());
    setResults(new Map());
    setVerdict(null);
    setCoachOpen(false);

    const url = `${API}/quiz/${topic}/session?limit=10${userId ? `&user_id=${userId}` : ""}`;
    fetch(url)
      .then((r) => {
        if (!r.ok) throw new Error(`${r.status}`);
        return r.json();
      })
      .then((qs: Question[]) => {
        if (qs.length === 0) {
          setLoadError("No questions available for this topic yet.");
          setPhase("error");
        } else {
          setQuestions(qs);
          setPhase("quiz");
        }
      })
      .catch(() => {
        setLoadError("Failed to load session. Please try again.");
        setPhase("error");
      });
  }

  useEffect(() => {
    loadSession();
    return () => {
      if (verdictTimerRef.current) clearTimeout(verdictTimerRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [topic]);

  const currentQuestion = questions[currentIndex] ?? null;
  const currentAnswers = currentQuestion ? (answers.get(currentQuestion.id) ?? []) : [];
  const currentResult = currentQuestion ? (results.get(currentQuestion.id) ?? null) : null;

  const answeredCount = results.size;
  const correctCount = Array.from(results.values()).filter((r) => r.result === "correct").length;

  const tagPerformance = computeTagPerformance(questions, results);
  const recentWrongPrompts = questions
    .filter((q) => results.get(q.id)?.result === "incorrect")
    .slice(0, 5)
    .map((q) => q.prompt);

  function toggleAnswer(id: string) {
    if (!currentQuestion || currentResult) return;
    const qid = currentQuestion.id;
    setAnswers((prev) => {
      const next = new Map(prev);
      const cur = next.get(qid) ?? [];
      if (currentQuestion.type === "single_choice") {
        next.set(qid, [id]);
      } else {
        next.set(qid, cur.includes(id) ? cur.filter((a) => a !== id) : [...cur, id]);
      }
      return next;
    });
  }

  async function handleSubmit() {
    if (!currentQuestion || currentAnswers.length === 0 || isSubmitting || currentResult) return;
    setIsSubmitting(true);
    try {
      const r = await fetch(`${API}/quiz/${topic}/${currentQuestion.id}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answers: currentAnswers, user_id: userId || null }),
      });
      if (!r.ok) throw new Error(`${r.status}`);
      const res: SubmitResult = await r.json();
      setResults((prev) => new Map(prev).set(currentQuestion.id, res));
      setVerdict(res);
      verdictTimerRef.current = setTimeout(() => {
        setVerdict(null);
        if (currentIndex < questions.length - 1) {
          setCurrentIndex((i) => i + 1);
        }
      }, 1000);
    } catch {
      // leave unanswered
    } finally {
      setIsSubmitting(false);
    }
  }

  function goTo(index: number) {
    if (verdictTimerRef.current) {
      clearTimeout(verdictTimerRef.current);
      verdictTimerRef.current = null;
    }
    setVerdict(null);
    setCurrentIndex(index);
  }

  // ── Render ─────────────────────────────────────────────────────────────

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
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-6 text-center text-red-600">
          {loadError}
        </div>
        <button
          onClick={loadSession}
          className="w-full rounded-xl bg-blue-600 px-4 py-3 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
        >
          Retry
        </button>
      </div>
    );
  }

  if (phase === "summary") {
    return (
      <>
        <SessionSummary
          questions={questions}
          results={results}
          onRestart={loadSession}
          onBack={onBack}
          onAskCoach={() => setCoachOpen(true)}
        />
        <AICoachPanel
          isOpen={coachOpen}
          onClose={() => setCoachOpen(false)}
          topic={topic}
          tagPerformance={tagPerformance}
          recentWrongPrompts={recentWrongPrompts}
        />
      </>
    );
  }

  if (!currentQuestion) return null;

  return (
    <>
      <SessionHeader
        currentIndex={currentIndex}
        total={questions.length}
        correct={correctCount}
        answered={answeredCount}
        onFinish={() => setPhase("summary")}
        onAskCoach={() => setCoachOpen(true)}
      />

      <div className="space-y-5 pt-4">
        {/* Question card */}
        <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm space-y-5">
          {/* Meta */}
          <div className="flex flex-wrap gap-2">
            <span className="rounded-full bg-gray-100 px-3 py-1 text-xs font-medium text-gray-600">
              {currentQuestion.subtopic}
            </span>
            <span
              className={`rounded-full px-3 py-1 text-xs font-medium capitalize ${difficultyColor(currentQuestion.difficulty)}`}
            >
              {currentQuestion.difficulty}
            </span>
            {currentQuestion.type === "multi_choice" && (
              <span className="rounded-full bg-yellow-50 px-3 py-1 text-xs font-medium text-yellow-700">
                Select all that apply
              </span>
            )}
          </div>

          {/* Prompt */}
          <p className="text-base font-medium text-gray-900 leading-relaxed whitespace-pre-wrap">
            {currentQuestion.prompt}
          </p>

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
                <label
                  key={choice.id}
                  className={`flex items-start gap-3 rounded-xl border px-4 py-3 text-sm transition-colors ${cls} ${submitted ? "cursor-default" : "cursor-pointer"}`}
                >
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

          {/* Inline verdict */}
          {verdict && <InlineVerdict result={verdict} />}

          {/* Explanation */}
          {currentResult && !verdict && currentResult.explanation && (
            <div className="rounded-lg bg-blue-50 border border-blue-100 px-4 py-3">
              <p className="text-xs font-semibold uppercase tracking-wide text-blue-500 mb-1">
                Explanation
              </p>
              <p className="text-sm text-gray-700 leading-relaxed">{currentResult.explanation}</p>
            </div>
          )}

          {/* Submit */}
          {!currentResult && (
            <button
              onClick={handleSubmit}
              disabled={currentAnswers.length === 0 || isSubmitting}
              className="w-full rounded-xl bg-blue-600 px-4 py-3 text-sm font-semibold text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {isSubmitting ? "Submitting…" : "Submit Answer"}
            </button>
          )}
        </div>

        {/* Prev / Next */}
        <div className="flex gap-3">
          <button
            onClick={() => goTo(currentIndex - 1)}
            disabled={currentIndex === 0}
            className="flex-1 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
          >
            ← Previous
          </button>
          <button
            onClick={() => goTo(currentIndex + 1)}
            disabled={currentIndex === questions.length - 1}
            className="flex-1 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
          >
            Next →
          </button>
        </div>

        {/* Dot navigator */}
        <div className="flex flex-wrap gap-2 justify-center">
          {questions.map((q, i) => {
            const r = results.get(q.id);
            let dot = "bg-gray-200 text-gray-600";
            if (r?.result === "correct") dot = "bg-green-400 text-white";
            else if (r?.result === "incorrect") dot = "bg-red-400 text-white";
            else if (i === currentIndex) dot = "bg-blue-500 text-white";
            return (
              <button
                key={q.id}
                onClick={() => goTo(i)}
                className={`h-7 w-7 rounded-full text-xs font-semibold transition-colors ${dot}`}
              >
                {i + 1}
              </button>
            );
          })}
        </div>
      </div>

      <AICoachPanel
        isOpen={coachOpen}
        onClose={() => setCoachOpen(false)}
        topic={topic}
        tagPerformance={tagPerformance}
        recentWrongPrompts={recentWrongPrompts}
      />
    </>
  );
}
