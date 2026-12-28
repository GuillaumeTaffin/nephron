import { heightAt, type Turn } from "@harbour/port";

export type Point = readonly [moment: number, height: number];

/** The points of the tide chart, one for each step, without those that nobody knows. */
export const pointsOf = (turns: readonly Turn[], step: number): readonly Point[] => {
  const [first, last] = [turns[0], turns.at(-1)];
  if (first === undefined || last === undefined) return [];
  const count = Math.floor((last.at - first.at) / step) + 1;
  return Array.from({ length: count }, (_, index) => first.at + index * step).flatMap(
    (moment): readonly Point[] => {
      const height = heightAt(turns, moment);
      return height === null ? [] : [[moment, Math.round(height * 100) / 100]];
    },
  );
};
