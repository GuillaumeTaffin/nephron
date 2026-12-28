import type { Happening } from "@harbour/port";

const needs: Readonly<Record<Happening["_tag"], readonly string[]>> = {
  Announced: ["call", "ship", "name", "kind", "from"],
  Moored: ["call", "berth"],
  Shifted: ["call", "from", "to"],
  Ordered: ["call", "order", "service", "note"],
  Done: ["order", "report"],
  Refused: ["order", "why"],
  Noted: ["call", "text"],
  Sailed: ["call", "to"],
};

const isRecord = (value: unknown): value is Readonly<Record<string, unknown>> =>
  typeof value === "object" && value !== null && !Array.isArray(value);

const isEvent = (value: unknown): value is Happening => {
  if (!isRecord(value) || typeof value["at"] !== "number") return false;
  if (!isRecord(value["source"]) || typeof value["source"]["by"] !== "string") return false;
  const fields = Object.entries(needs).find(([tag]) => tag === value["_tag"])?.[1];
  return fields?.every((field) => typeof value[field] === "string") ?? false;
};

/** An event from a line of the file or from outside, or null when it is none. */
export const eventOf = (line: string): Happening | null => {
  try {
    const value: unknown = JSON.parse(line);
    return isEvent(value) ? value : null;
  } catch {
    return null;
  }
};
