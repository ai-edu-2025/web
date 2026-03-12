import Link from "next/link";
import { notFound } from "next/navigation";
import { QuizSession } from "@/components/QuizSession";
import { TOPICS } from "@/lib/topics";

const TEST_COUNTS = [10, 20, 50] as const;

export default async function SessionPage({
  params,
  searchParams,
}: {
  params: Promise<{ topic: string }>;
  searchParams: Promise<{ mode?: string; count?: string }>;
}) {
  const { topic: slug } = await params;
  const sp = await searchParams;
  const topic = TOPICS.find((t) => t.slug === slug);
  if (!topic) notFound();

  const mode = sp.mode === "test" ? "test" : "training";
  const countRaw = sp.count != null ? parseInt(sp.count, 10) : NaN;
  const questionLimit =
    mode === "test" && Number.isInteger(countRaw) && TEST_COUNTS.includes(countRaw as 10 | 20 | 50)
      ? (countRaw as 10 | 20 | 50)
      : undefined;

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
          {topic.icon} {topic.title} — Quiz session
        </h1>

        <QuizSession
          topic={slug}
          backHref={`/topics/${slug}`}
          mode={mode}
          questionLimit={questionLimit}
        />
      </div>
    </main>
  );
}
