import Link from "next/link";
import { notFound } from "next/navigation";
import { QuizSession } from "@/components/QuizSession";
import { TOPICS } from "@/lib/topics";

export default async function SessionPage({
  params,
}: {
  params: Promise<{ topic: string }>;
}) {
  const { topic: slug } = await params;
  const topic = TOPICS.find((t) => t.slug === slug);
  if (!topic) notFound();

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-2xl px-4 py-12 sm:px-6 lg:px-8">
        {/* Breadcrumb */}
        <nav className="mb-8 text-sm text-gray-500">
          <Link href="/" className="hover:text-blue-600">
            Home
          </Link>{" "}
          /{" "}
          <Link href={`/topics/${slug}`} className="hover:text-blue-600">
            {topic.title}
          </Link>{" "}
          / <span className="text-gray-900">Session</span>
        </nav>

        <h1 className="mb-6 text-2xl font-bold text-gray-900">
          {topic.icon} {topic.title} — Adaptive Session
        </h1>

        <QuizSession
          topic={slug}
          backHref={`/topics/${slug}`}
        />
      </div>
    </main>
  );
}
