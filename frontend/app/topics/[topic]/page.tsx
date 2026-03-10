import Link from "next/link";
import { notFound } from "next/navigation";
import { TOPICS } from "@/lib/topics";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface QuestionSummary {
  id: string;
  subtopic: string;
  difficulty: string;
  type: string;
  prompt: string;
}

async function fetchQuestions(slug: string): Promise<QuestionSummary[]> {
  try {
    const r = await fetch(`${API}/quiz/${slug}`, { next: { revalidate: 60 } });
    if (!r.ok) return [];
    return r.json();
  } catch {
    return [];
  }
}

const difficultyBadge: Record<string, string> = {
  easy: "bg-green-100 text-green-700",
  medium: "bg-yellow-100 text-yellow-700",
  hard: "bg-orange-100 text-orange-700",
  expert: "bg-red-100 text-red-700",
};

export default async function TopicPage({
  params,
}: {
  params: Promise<{ topic: string }>;
}) {
  const { topic: slug } = await params;
  const topic = TOPICS.find((t) => t.slug === slug);
  if (!topic) notFound();

  const questions = await fetchQuestions(slug);
  const quizQuestions = questions.filter(
    (q) => q.type === "single_choice" || q.type === "multi_choice"
  );

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
        {/* Breadcrumb */}
        <nav className="mb-8 text-sm text-gray-500">
          <Link href="/" className="hover:text-blue-600">
            Home
          </Link>{" "}
          / <span className="text-gray-900">{topic.title}</span>
        </nav>

        {/* Header */}
        <div className="mb-10 flex items-center gap-4">
          <span className="text-5xl">{topic.icon}</span>
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{topic.title}</h1>
            <p className="mt-1 text-gray-500">{topic.description}</p>
          </div>
        </div>

        {/* Quizzes */}
        <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="text-lg font-semibold text-gray-900">📝 Quizzes</h2>
            {quizQuestions.length >= 3 ? (
              <Link
                href={`/quiz/${slug}/session`}
                className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 transition-colors shrink-0"
              >
                Start 10-Question Session →
              </Link>
            ) : (
              <span
                title="Need at least 3 questions to start a session"
                className="cursor-not-allowed rounded-xl bg-gray-100 px-4 py-2 text-sm font-semibold text-gray-400 shrink-0"
              >
                Start 10-Question Session →
              </span>
            )}
          </div>
          {quizQuestions.length === 0 ? (
            <p className="text-sm text-gray-500">No quizzes available yet. Check back soon!</p>
          ) : (
            <ul className="space-y-3">
              {quizQuestions.map((q, i) => (
                <li key={q.id}>
                  <Link
                    href={`/quiz/${slug}/${q.id}`}
                    className="flex items-start justify-between gap-4 rounded-xl border border-gray-100 px-4 py-3 hover:border-blue-300 hover:bg-blue-50 transition-colors group"
                  >
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-gray-800 group-hover:text-blue-700 line-clamp-2">
                        Q{i + 1}. {q.prompt}
                      </p>
                      <p className="mt-1 text-xs text-gray-400">{q.subtopic}</p>
                    </div>
                    <span
                      className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold capitalize ${
                        difficultyBadge[q.difficulty] ?? "bg-gray-100 text-gray-600"
                      }`}
                    >
                      {q.difficulty}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Coding Challenges — placeholder */}
        <div className="mt-6 rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">💻 Coding Challenges</h2>
          <p className="text-sm text-gray-500">No challenges available yet. Check back soon!</p>
        </div>
      </div>
    </main>
  );
}
