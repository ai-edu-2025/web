const USER_ID_KEY = "ai_edu_user_id";

/**
 * Returns a stable anonymous user ID, creating and persisting one on first call.
 * Safe to call server-side (returns empty string if localStorage unavailable).
 */
export function getUserId(): string {
  if (typeof window === "undefined") return "";
  let id = localStorage.getItem(USER_ID_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(USER_ID_KEY, id);
  }
  return id;
}
