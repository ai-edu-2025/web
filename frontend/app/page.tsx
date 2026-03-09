import { TopicCard } from "@/components/TopicCard";
import { TOPICS } from "@/lib/topics";

export default function Home() {
  return (
    <main className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-12 text-center">
          <h1 className="text-4xl font-bold tracking-tight text-gray-900 sm:text-5xl">
            AI Education Platform
          </h1>
          <p className="mt-4 text-lg text-gray-500">
            Master algorithms, ML, deep learning, CUDA, and more through quizzes and coding challenges.
          </p>
        </div>

        {/* Topic Grid */}
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {TOPICS.map((topic) => (
            <TopicCard key={topic.slug} topic={topic} />
          ))}
        </div>
      </div>
    </main>
  );
}
