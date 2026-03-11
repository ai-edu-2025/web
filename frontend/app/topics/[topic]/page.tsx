import Link from "next/link";
import { notFound } from "next/navigation";
import { TOPICS } from "@/lib/topics";
import { TopicActivity } from "@/components/TopicActivity";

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

        {/* Your activity + Start session (client: reads from localStorage) */}
        <TopicActivity topicSlug={slug} />

        {/* Coding Challenges — placeholder */}
        <div className="mt-6 rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">💻 Coding Challenges</h2>
          <p className="text-sm text-gray-500">No challenges available yet. Check back soon!</p>
        </div>
      </div>
    </main>
  );
}
