import { join } from "node:path";
import { Effect, FileSystem } from "effect";

const name = /^events-(\d{4}-\d{2}-\d{2})\.jsonl$/u;

/** Copies to keep: one for each of the last days, then one for each month. */
export const kept = (days: readonly string[], recent = 7): readonly string[] => {
  const sorted = days.toSorted().toReversed();
  const months = new Set<string>();
  return sorted.filter((day, index) => {
    const month = day.slice(0, 7);
    const isFirst = !months.has(month);
    months.add(month);
    return index < recent || isFirst;
  });
};

/** Copies the file for a day, and takes away the copies that are no longer needed. */
export const backUp = Effect.fnUntraced(function* (file: string, folder: string, day: string) {
  const files = yield* FileSystem.FileSystem;
  yield* files.makeDirectory(folder, { recursive: true });
  yield* files.copyFile(file, join(folder, `events-${day}.jsonl`));
  const days = (yield* files.readDirectory(folder)).flatMap((entry) => name.exec(entry)?.[1] ?? []);
  const keep = new Set(kept(days));
  const gone = days.filter((one) => !keep.has(one));
  yield* Effect.forEach(gone, (one) => files.remove(join(folder, `events-${one}.jsonl`)));
  return { kept: keep.size, removed: gone.length };
});
