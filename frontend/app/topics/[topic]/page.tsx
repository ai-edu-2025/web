import Link from "next/link";
import { notFound } from "next/navigation";
import { TOPICS } from "@/lib/topics";

export default async function TopicPage({
  params,
}: {
  params: Promise<{ topic: string }>;
}) {
  const { topic: slug } = await params;
  const topic = TOPICS.find((t) => t.slug === slug);
  if (!topic) notFound();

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

        {/* Sections */}
        <div className="grid gap-6 sm:grid-cols-2">
          <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-lg font-semibold text-gray-900">📝 Quizzes</h2>
            <p className="text-gray-500 text-sm">No quizzes available yet. Check back soon!</p>
          </div>
          <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-lg font-semibold text-gray-900">💻 Coding Challenges</h2>
            <p className="text-gray-500 text-sm">No challenges available yet. Check back soon!</p>
          </div>
        </div>
      </div>
    </main>
  );
}
