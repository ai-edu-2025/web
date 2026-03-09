"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ResultPanel } from "./ResultPanel";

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
}

interface SubmitResult {
  result: "correct" | "incorrect";
  score: number;
  correct_answers: string[];
  explanation: string | null;
}

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function QuizPlayer({
  topic,
  questionId,
}: {
  topic: string;
  questionId: string;
}) {
  const router = useRouter();
  const [question, setQuestion] = useState<Question | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [selected, setSelected] = useState<string[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitResult, setSubmitResult] = useState<SubmitResult | null>(null);

  useEffect(() => {
    fetch(`${API}/quiz/${topic}/${questionId}`)
      .then((r) => {
        if (!r.ok) throw new Error(`${r.status}`);
        return r.json();
      })
      .then(setQuestion)
      .catch(() => setLoadError("Failed to load question. Please try again."));
  }, [topic, questionId]);

  function toggleAnswer(id: string) {
    if (!question) return;
    if (question.type === "single_choice") {
      setSelected([id]);
    } else {
      setSelected((prev) =>
        prev.includes(id) ? prev.filter((a) => a !== id) : [...prev, id]
      );
    }
  }

  async function handleSubmit() {
    if (!question || selected.length === 0) return;
    setIsSubmitting(true);
    try {
      const r = await fetch(`${API}/quiz/${topic}/${questionId}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answers: selected }),
      });
      if (!r.ok) throw new Error(`${r.status}`);
      setSubmitResult(await r.json());
    } catch {
      setLoadError("Submission failed. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleRetry() {
    setSelected([]);
    setSubmitResult(null);
  }

  // ── Loading ───────────────────────────────────────────────────────────────
  if (!question && !loadError) {
    return (
      <div className="flex items-center justify-center py-20 text-gray-400">
        <svg className="mr-3 h-5 w-5 animate-spin" viewBox="0 0 24 24" fill="none">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
        </svg>
        Loading question…
      </div>
    );
  }

  // ── Error ─────────────────────────────────────────────────────────────────
  if (loadError) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-6 text-center text-red-600">
        {loadError}
      </div>
    );
  }

  // ── Result ────────────────────────────────────────────────────────────────
  if (submitResult && question) {
    return (
      <ResultPanel
        result={submitResult.result}
        score={submitResult.score}
        correctAnswers={submitResult.correct_answers}
        explanation={submitResult.explanation}
        choices={question.choices}
        onRetry={handleRetry}
        onBack={() => router.push(`/topics/${topic}`)}
      />
    );
  }

  // ── Quiz ──────────────────────────────────────────────────────────────────
  return (
    <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm space-y-6">
      {/* Meta */}
      <div className="flex flex-wrap gap-2">
        <span className="rounded-full bg-gray-100 px-3 py-1 text-xs font-medium text-gray-600">
          {question!.subtopic}
        </span>
        <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-600 capitalize">
          {question!.difficulty}
        </span>
        {question!.type === "multi_choice" && (
          <span className="rounded-full bg-yellow-50 px-3 py-1 text-xs font-medium text-yellow-700">
            Select all that apply
          </span>
        )}
      </div>

      {/* Prompt */}
      <p className="text-base font-medium text-gray-900 leading-relaxed whitespace-pre-wrap">
        {question!.prompt}
      </p>

      {/* Choices */}
      <div className="space-y-2">
        {question!.choices.map((choice) => {
          const isSelected = selected.includes(choice.id);
          return (
            <label
              key={choice.id}
              className={`flex cursor-pointer items-start gap-3 rounded-xl border px-4 py-3 text-sm transition-colors ${
                isSelected
                  ? "border-blue-400 bg-blue-50 text-blue-900"
                  : "border-gray-200 bg-white text-gray-700 hover:bg-gray-50"
              }`}
            >
              <input
                type={question!.type === "single_choice" ? "radio" : "checkbox"}
                name="quiz-answer"
                value={choice.id}
                checked={isSelected}
                onChange={() => toggleAnswer(choice.id)}
                className="mt-0.5 shrink-0 accent-blue-600"
              />
              <span>{choice.text}</span>
            </label>
          );
        })}
      </div>

      {/* Submit */}
      <button
        onClick={handleSubmit}
        disabled={selected.length === 0 || isSubmitting}
        className="w-full rounded-xl bg-blue-600 px-4 py-3 text-sm font-semibold text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-40"
      >
        {isSubmitting ? "Submitting…" : "Submit Answer"}
      </button>
    </div>
  );
}
