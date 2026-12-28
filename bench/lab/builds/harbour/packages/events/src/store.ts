import type { Happening } from "@harbour/port";
import { Effect, FileSystem } from "effect";
import { eventOf } from "./read.ts";

export type Stored = { readonly number: number; readonly event: Happening };

/** The events of the port: one line of JSON for each, only ever added to. */
export const openStore = Effect.fnUntraced(function* (file: string) {
  const files = yield* FileSystem.FileSystem;
  const text = (yield* files.exists(file)) ? yield* files.readFileString(file) : "";
  const events: Happening[] = [];
  // The last line can be cut off, when the machine stopped in the middle of it.
  for (const line of text.split("\n").slice(0, -1)) {
    const event = eventOf(line);
    if (event !== null) events.push(event);
  }
  return {
    add: Effect.fnUntraced(function* (event: Happening) {
      yield* files.writeFileString(file, `${JSON.stringify(event)}\n`, { flag: "a" });
      events.push(event);
      return events.length;
    }),
    after: (number: number): readonly Stored[] =>
      events.slice(number).map((event, index) => ({ number: number + index + 1, event })),
    count: (): number => events.length,
  };
});
