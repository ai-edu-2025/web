"use client";

interface SessionHeaderProps {
  currentIndex: number;
  total: number;
  correct: number;
  answered: number;
  onFinish: () => void;
  onAskCoach: () => void;
  /** When set (test mode), show "Question X of Y". When undefined (training), show "Question X" only. */
  showTotal?: boolean;
}

export function SessionHeader({
  currentIndex,
  total,
  correct,
  answered,
  onFinish,
  onAskCoach,
  showTotal = false,
}: SessionHeaderProps) {
  const pct = total > 0 ? Math.round(((currentIndex + 1) / total) * 100) : 0;

  return (
    <div className="sticky top-0 z-10 bg-white border-b border-gray-200 shadow-sm">
      <div className="mx-auto max-w-2xl px-4 py-3 sm:px-6 lg:px-8">
        <div className="flex items-center gap-4">
          {/* Score */}
          <div className="flex items-center gap-1.5 rounded-full bg-gray-100 px-3 py-1 text-sm font-medium text-gray-700 shrink-0">
            <span className="text-green-500">✓</span>
            <span>
              {correct} / {answered}
            </span>
          </div>

          {/* Progress: test mode shows "X of Y", training shows "X" only */}
          <div className="flex-1 space-y-0.5 min-w-0">
            <div className="text-xs text-gray-400">
              Question {currentIndex + 1}
              {showTotal ? ` of ${total}` : ""}
            </div>
            <div className="h-1.5 w-full rounded-full bg-gray-200">
              <div
                className="h-1.5 rounded-full bg-blue-500 transition-all"
                style={{ width: `${pct}%` }}
              />
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-2 shrink-0">
            <button
              onClick={onAskCoach}
              className="rounded-lg bg-purple-50 px-3 py-1.5 text-xs font-medium text-purple-700 hover:bg-purple-100 transition-colors"
            >
              Ask AI Coach
            </button>
            <button
              onClick={onFinish}
              className="rounded-lg border border-gray-200 px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50 transition-colors"
            >
              Finish
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
