interface Choice {
  id: string;
  text: string;
}

interface ResultPanelProps {
  result: "correct" | "incorrect";
  score: number;
  correctAnswers: string[];
  explanation: string | null;
  choices: Choice[];
  onBack: () => void;
  onRetry?: () => void;
}

export function ResultPanel({
  result,
  correctAnswers,
  explanation,
  choices,
  onBack,
  onRetry,
}: ResultPanelProps) {
  const isCorrect = result === "correct";

  return (
    <div className="mt-6 rounded-2xl border bg-white p-6 shadow-sm space-y-5">
      {/* Verdict */}
      <div
        className={`flex items-center gap-3 rounded-xl px-4 py-3 ${
          isCorrect
            ? "bg-green-50 border border-green-200"
            : "bg-red-50 border border-red-200"
        }`}
      >
        <span className="text-2xl">{isCorrect ? "✅" : "❌"}</span>
        <span
          className={`text-lg font-semibold ${
            isCorrect ? "text-green-700" : "text-red-700"
          }`}
        >
          {isCorrect ? "Correct!" : "Incorrect"}
        </span>
      </div>

      {/* Choices with correct highlighted */}
      <div className="space-y-2">
        <p className="text-sm font-medium text-gray-500">Correct answer{correctAnswers.length > 1 ? "s" : ""}:</p>
        {choices.map((choice) => {
          const isCorrectChoice = correctAnswers.includes(choice.id);
          return (
            <div
              key={choice.id}
              className={`flex items-start gap-3 rounded-lg px-4 py-2.5 text-sm ${
                isCorrectChoice
                  ? "bg-green-50 border border-green-300 text-green-800 font-medium"
                  : "bg-gray-50 border border-gray-200 text-gray-500"
              }`}
            >
              <span className="mt-0.5 shrink-0">
                {isCorrectChoice ? "✓" : "○"}
              </span>
              <span>{choice.text}</span>
            </div>
          );
        })}
      </div>

      {/* Explanation */}
      {explanation && (
        <div className="rounded-lg bg-blue-50 border border-blue-100 px-4 py-3">
          <p className="text-xs font-semibold uppercase tracking-wide text-blue-500 mb-1">
            Explanation
          </p>
          <p className="text-sm text-gray-700 leading-relaxed">{explanation}</p>
        </div>
      )}

      {/* Navigation */}
      <div className="flex gap-3 pt-1">
        {onRetry && (
          <button
            onClick={onRetry}
            className="flex-1 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
          >
            Try Another
          </button>
        )}
        <button
          onClick={onBack}
          className="flex-1 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
        >
          Back to Topic
        </button>
      </div>
    </div>
  );
}
