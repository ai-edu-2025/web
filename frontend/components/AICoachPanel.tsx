"use client";

import { useEffect, useState } from "react";

// ── Types ──────────────────────────────────────────────────────────────────

export interface TagPerformance {
  tag: string;
  correct: number;
  total: number;
}

interface CoachResource {
  title: string;
  type: string;
  why: string;
}

interface CoachResponse {
  summary: string;
  resources: CoachResource[];
}

type CoachState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "done"; data: CoachResponse };

interface AICoachPanelProps {
  isOpen: boolean;
  onClose: () => void;
  topic: string;
  tagPerformance: TagPerformance[];
  recentWrongPrompts: string[];
}

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const TYPE_COLORS: Record<string, string> = {
  book: "bg-amber-50 text-amber-700",
  video: "bg-red-50 text-red-700",
  article: "bg-blue-50 text-blue-700",
  course: "bg-green-50 text-green-700",
};

// ── Component ──────────────────────────────────────────────────────────────

export function AICoachPanel({
  isOpen,
  onClose,
  topic,
  tagPerformance,
  recentWrongPrompts,
}: AICoachPanelProps) {
  const [state, setState] = useState<CoachState>({ status: "idle" });

  useEffect(() => {
    if (!isOpen) return;

    let cancelled = false;
    setState({ status: "loading" });

    fetch(`${API}/coach`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        topic,
        tag_performance: tagPerformance,
        recent_wrong_prompts: recentWrongPrompts,
      }),
    })
      .then((r) => {
        if (!r.ok) throw new Error(`${r.status}`);
        return r.json() as Promise<CoachResponse>;
      })
      .then((data) => {
        if (!cancelled) setState({ status: "done", data });
      })
      .catch(() => {
        if (!cancelled)
          setState({ status: "error", message: "Could not reach the AI Coach. Please try again." });
      });

    return () => {
      cancelled = true;
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 z-20 bg-black/30 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Drawer */}
      <div className="fixed inset-y-0 right-0 z-30 flex w-full max-w-md flex-col bg-white shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-gray-200 px-6 py-4">
          <div>
            <h2 className="text-base font-semibold text-gray-900">AI Study Coach</h2>
            <p className="text-xs text-gray-400 mt-0.5">Personalized feedback based on your session</p>
          </div>
          <button
            onClick={onClose}
            className="rounded-full p-1.5 text-gray-400 hover:bg-gray-100 hover:text-gray-600 transition-colors"
            aria-label="Close"
          >
            <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
              <path d="M6.28 5.22a.75.75 0 00-1.06 1.06L8.94 10l-3.72 3.72a.75.75 0 101.06 1.06L10 11.06l3.72 3.72a.75.75 0 101.06-1.06L11.06 10l3.72-3.72a.75.75 0 00-1.06-1.06L10 8.94 6.28 5.22z" />
            </svg>
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto px-6 py-5">
          {state.status === "loading" && (
            <div className="flex flex-col items-center justify-center py-20 gap-3 text-gray-400">
              <svg className="h-6 w-6 animate-spin" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
              </svg>
              <span className="text-sm">Analyzing your session…</span>
            </div>
          )}

          {state.status === "error" && (
            <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-4 text-sm text-red-600">
              {state.message}
            </div>
          )}

          {state.status === "done" && (
            <div className="space-y-6">
              {/* Summary */}
              <div className="rounded-xl bg-purple-50 border border-purple-100 px-4 py-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-purple-500 mb-2">
                  Performance Summary
                </p>
                <p className="text-sm text-gray-800 leading-relaxed">{state.data.summary}</p>
              </div>

              {/* Resources */}
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-gray-400 mb-3">
                  Recommended Resources
                </p>
                <div className="space-y-3">
                  {state.data.resources.map((r, i) => (
                    <div
                      key={i}
                      className="rounded-xl border border-gray-100 bg-white px-4 py-3 shadow-sm space-y-1.5"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <p className="text-sm font-medium text-gray-900 leading-snug">{r.title}</p>
                        <span
                          className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-medium capitalize ${
                            TYPE_COLORS[r.type] ?? "bg-gray-100 text-gray-600"
                          }`}
                        >
                          {r.type}
                        </span>
                      </div>
                      <p className="text-xs text-gray-500 leading-relaxed">{r.why}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="border-t border-gray-100 px-6 py-4">
          <button
            onClick={onClose}
            className="w-full rounded-xl bg-gray-900 px-4 py-2.5 text-sm font-medium text-white hover:bg-gray-700 transition-colors"
          >
            Back to Session
          </button>
        </div>
      </div>
    </>
  );
}
