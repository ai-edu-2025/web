import Link from "next/link";

export interface Topic {
  slug: string;
  title: string;
  description: string;
  icon: string;
  quizCount: number;
  codeCount: number;
  difficulty: "Beginner" | "Intermediate" | "Advanced" | "Expert";
}

const difficultyColor: Record<Topic["difficulty"], string> = {
  Beginner: "bg-green-100 text-green-700",
  Intermediate: "bg-yellow-100 text-yellow-700",
  Advanced: "bg-orange-100 text-orange-700",
  Expert: "bg-red-100 text-red-700",
};

export function TopicCard({ topic }: { topic: Topic }) {
  return (
    <Link href={`/topics/${topic.slug}`}>
      <div className="group flex flex-col gap-4 rounded-2xl border border-gray-200 bg-white p-6 shadow-sm transition-all hover:shadow-md hover:border-blue-300 cursor-pointer h-full">
        <div className="flex items-center justify-between">
          <span className="text-4xl">{topic.icon}</span>
          <span className={`text-xs font-semibold px-2 py-1 rounded-full ${difficultyColor[topic.difficulty]}`}>
            {topic.difficulty}
          </span>
        </div>
        <div>
          <h2 className="text-lg font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">
            {topic.title}
          </h2>
          <p className="mt-1 text-sm text-gray-500 line-clamp-2">{topic.description}</p>
        </div>
        <div className="mt-auto flex gap-4 text-sm text-gray-400">
          <span>📝 {topic.quizCount} quizzes</span>
          <span>💻 {topic.codeCount} challenges</span>
        </div>
      </div>
    </Link>
  );
}
