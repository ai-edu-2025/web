"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getHistory, type HistoryEntry } from "@/lib/quizHistory";

export function TopicActivity({ topicSlug }: { topicSlug: string }) {
  const [history, setHistory] = useState<HistoryEntry[]>([]);

  useEffect(() => {
    setHistory(getHistory(topicSlug));
  }, [topicSlug]);

  return (
    <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm space-y-4">
      <div className="mb-4">
        <h2 className="text-lg font-semibold text-gray-900">Your activity</h2>
      </div>
      {history.length === 0 ? (
        <p className="text-sm text-gray-500">
          No activity yet. Start a session to see your history.
        </p>
      ) : (
        <ul className="space-y-3">
          {history.map((entry, i) => (
            <li
              key={`${entry.at}-${i}`}
              className="flex items-start justify-between gap-4 rounded-xl border border-gray-100 px-4 py-3 text-sm"
            >
              <div className="min-w-0 flex-1">
                <p className="text-gray-800 line-clamp-2">
                  {entry.prompt || "Question"}
                </p>
                {entry.subtopic && (
                  <p className="mt-0.5 text-xs text-gray-400">{entry.subtopic}</p>
                )}
              </div>
              <div className="shrink-0 flex items-center gap-2">
                {entry.difficulty && (
                  <span className="rounded-full bg-gray-100 px-2 py-0.5 text-xs capitalize text-gray-600">
                    {entry.difficulty}
                  </span>
                )}
                <span
                  className={
                    entry.result === "correct"
                      ? "text-green-600 font-medium"
                      : "text-red-600 font-medium"
                  }
                >
                  {entry.result === "correct" ? "✓" : "✗"}
                </span>
                <span className="text-xs text-gray-400">
                  {new Date(entry.at).toLocaleDateString(undefined, {
                    month: "short",
                    day: "numeric",
                  })}
                </span>
              </div>
            </li>
          ))}
        </ul>
      )}

      <div className="mt-6 pt-6 border-t border-gray-200">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">Start session</h3>
        <div className="flex flex-wrap gap-3">
          <Link
            href={`/quiz/${topicSlug}/session?mode=training`}
            className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 transition-colors"
          >
            Training — unlimited
          </Link>
          <Link
            href={`/quiz/${topicSlug}/session?mode=test&count=10`}
            className="rounded-xl border border-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
          >
            Test — Quick 10
          </Link>
          <Link
            href={`/quiz/${topicSlug}/session?mode=test&count=20`}
            className="rounded-xl border border-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
          >
            Test — Quick 20
          </Link>
          <Link
            href={`/quiz/${topicSlug}/session?mode=test&count=50`}
            className="rounded-xl border border-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
          >
            Test — Big 50
          </Link>
        </div>
      </div>
    </div>
  );
}
