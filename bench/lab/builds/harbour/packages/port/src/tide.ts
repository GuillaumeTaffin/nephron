import type { Span } from "./clock.ts";

/** High or low water, in metres above the chart. */
export type Turn = { readonly at: number; readonly height: number };

/** The water between two turns follows half a cosine. */
export const heightAt = (turns: readonly Turn[], moment: number): number | null => {
  const next = turns.findIndex((turn) => turn.at >= moment);
  const [before, after] = [turns[next - 1], turns[next]];
  if (after?.at === moment) return after.height;
  if (before === undefined || after === undefined) return null;
  const share = (moment - before.at) / (after.at - before.at);
  const middle = (before.height + after.height) / 2;
  return middle + ((before.height - after.height) / 2) * Math.cos(Math.PI * share);
};

/** When the water is at least so high, looked at every few minutes. */
export const windowsOf = (turns: readonly Turn[], height: number, step = 5): readonly Span[] => {
  const found: Span[] = [];
  const [first, last] = [turns[0], turns.at(-1)];
  if (first === undefined || last === undefined) return found;
  let from: number | null = null;
  for (let moment = first.at; moment <= last.at; moment += step) {
    const isHigh = (heightAt(turns, moment) ?? 0) >= height;
    if (isHigh && from === null) from = moment;
    if (!isHigh && from !== null) {
      found.push({ from, to: moment - step });
      from = null;
    }
  }
  if (from !== null) found.push({ from, to: last.at });
  return found;
};
