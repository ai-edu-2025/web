/** Shared API types for the AI-generated session endpoints. */

export interface Choice {
  id: string;
  text: string;
}

export interface QuestionDetail {
  id: string;
  topic: string;
  subtopic: string;
  difficulty: string;
  type: "single_choice" | "multi_choice";
  prompt: string;
  choices: Choice[];
  tags: string[];
  starter_code?: string | null;
}

export interface SessionStartResponse {
  session_id: string;
  questions: QuestionDetail[];
}

export interface NextQuestionResponse {
  status: "ok" | "pending";
  question: QuestionDetail | null;
  question_key: string | null;
}

export interface SubmitResult {
  result: "correct" | "incorrect";
  score: number;
  correct_answers: string[];
  explanation: string | null;
}

export interface TagPerformance {
  tag: string;
  correct: number;
  total: number;
}
