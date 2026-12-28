import type { Turn } from "@harbour/port";
import { Effect, Ref } from "effect";

/** "Mon 06:32 4.41 m" comes as "0392 0441": minutes of the week, and centimetres. */
export const levelOf = (line: string): Turn | null => {
  const [, minutes, height] = /^(\d{4,5}) (-?\d{4})$/u.exec(line.trim()) ?? [];
  return minutes === undefined ? null : { at: Number(minutes), height: Number(height) / 100 };
};

/** Follows the gauge at the pier, and remembers when the water turned. */
export const openGauge = Effect.gen(function* () {
  const levels = yield* Ref.make<readonly Turn[]>([]);
  return {
    hear: (line: string) =>
      Ref.update(levels, (all) => {
        const level = levelOf(line);
        return level === null ? all : [...all, level];
      }),
    turns: Ref.get(levels).pipe(
      Effect.map((all) =>
        all.filter((level, index) => {
          const [before, after] = [all[index - 1], all[index + 1]];
          if (before === undefined || after === undefined) return false;
          return (level.height - before.height) * (after.height - level.height) < 0;
        }),
      ),
    ),
  };
});
