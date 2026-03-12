/**
 * Client-side quiz history per topic (localStorage).
 * No backend API until user system exists.
 */

const STORAGE_KEY_PREFIX = "ai_edu_quiz_history_";
const MAX_ENTRIES_PER_TOPIC = 50;
const PROMPT_TRUNCATE_LEN = 80;

export interface HistoryEntry {
  prompt: string;
  result: "correct" | "incorrect";
  at: string; // ISO timestamp
  difficulty?: string;
  subtopic?: string;
}

function storageKey(topic: string): string {
  return `${STORAGE_KEY_PREFIX}${topic}`;
}

function safeParse<T>(json: string, fallback: T): T {
  try {
    const out = JSON.parse(json) as T;
    return Array.isArray(out) ? out : fallback;
  } catch {
    return fallback;
  }
}

/**
 * Returns recent quiz history for a topic (newest first).
 * Safe to call server-side (returns []).
 */
export function getHistory(topic: string): HistoryEntry[] {
  if (typeof window === "undefined") return [];
  const key = storageKey(topic);
  const raw = localStorage.getItem(key);
  const entries = raw ? safeParse<HistoryEntry[]>(raw, []) : [];
  return entries.slice(0, MAX_ENTRIES_PER_TOPIC);
}

/**
 * Appends one entry to the topic's history and trims to cap.
 */
export function appendHistory(topic: string, entry: Omit<HistoryEntry, "prompt"> & { prompt?: string }): void {
  if (typeof window === "undefined") return;
  const key = storageKey(topic);
  const raw = localStorage.getItem(key);
  const list = raw ? safeParse<HistoryEntry[]>(raw, []) : [];
  const prompt = (entry.prompt ?? "").slice(0, PROMPT_TRUNCATE_LEN);
  const full: HistoryEntry = {
    prompt,
    result: entry.result,
    at: entry.at ?? new Date().toISOString(),
    difficulty: entry.difficulty,
    subtopic: entry.subtopic,
  };
  list.unshift(full);
  const trimmed = list.slice(0, MAX_ENTRIES_PER_TOPIC);
  localStorage.setItem(key, JSON.stringify(trimmed));
}
