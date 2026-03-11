import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import { getHistory, appendHistory } from "./quizHistory";

const TOPIC = "java";

describe("quizHistory", () => {
  let storage: Record<string, string>;

  beforeEach(() => {
    storage = {};
    const mockStorage = {
      getItem(key: string) {
        return storage[key] ?? null;
      },
      setItem(key: string, value: string) {
        storage[key] = value;
      },
    };
    vi.stubGlobal("window", { localStorage: mockStorage });
    vi.stubGlobal("localStorage", mockStorage);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("getHistory returns [] when no data", () => {
    expect(getHistory(TOPIC)).toEqual([]);
  });

  it("appendHistory adds entry and getHistory returns it", () => {
    appendHistory(TOPIC, {
      prompt: "What is a CompletableFuture?",
      result: "correct",
      at: "2026-03-11T12:00:00.000Z",
    });
    const list = getHistory(TOPIC);
    expect(list).toHaveLength(1);
    expect(list[0].prompt).toBe("What is a CompletableFuture?");
    expect(list[0].result).toBe("correct");
    expect(list[0].at).toBe("2026-03-11T12:00:00.000Z");
  });

  it("appendHistory truncates prompt to 80 chars", () => {
    const long = "a".repeat(100);
    appendHistory(TOPIC, { prompt: long, result: "incorrect", at: new Date().toISOString() });
    const list = getHistory(TOPIC);
    expect(list[0].prompt).toHaveLength(80);
    expect(list[0].prompt).toBe("a".repeat(80));
  });

  it("entries are newest first", () => {
    appendHistory(TOPIC, { prompt: "First", result: "correct", at: "2026-03-11T10:00:00.000Z" });
    appendHistory(TOPIC, { prompt: "Second", result: "incorrect", at: "2026-03-11T11:00:00.000Z" });
    const list = getHistory(TOPIC);
    expect(list[0].prompt).toBe("Second");
    expect(list[1].prompt).toBe("First");
  });

  it("caps at 50 entries per topic", () => {
    for (let i = 0; i < 55; i++) {
      appendHistory(TOPIC, {
        prompt: `Q${i}`,
        result: "correct",
        at: new Date().toISOString(),
      });
    }
    const list = getHistory(TOPIC);
    expect(list).toHaveLength(50);
    expect(list[0].prompt).toBe("Q54");
    expect(list[49].prompt).toBe("Q5");
  });

  it("getHistory returns [] when window is undefined", () => {
    vi.unstubAllGlobals();
    expect(getHistory(TOPIC)).toEqual([]);
  });
});
