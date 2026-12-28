import type { Span } from "./clock.ts";
import type { Kind } from "./ship.ts";

/** The upper end of each force, in knots. */
const forces = [1, 4, 7, 11, 17, 22, 28, 34, 41, 48, 56, 64] as const;

export const beaufort = (knots: number): number => {
  const force = forces.findIndex((limit) => knots < limit);
  return force < 0 ? 12 : force;
};

const limits: Readonly<Record<Kind, number>> = {
  tug: 10,
  ferry: 8,
  bulk: 7,
  tanker: 6,
  container: 6,
  cruise: 6,
};

export const mayMove = (kind: Kind, knots: number): boolean => beaufort(knots) <= limits[kind];

export type Gust = Span & { readonly knots: number };

/** When a ship of this kind has to stay where it is. Spans that touch are one. */
export const closedFor = (kind: Kind, gusts: readonly Gust[]): readonly Span[] => {
  const closed: Span[] = [];
  for (const { from, to, knots } of gusts.toSorted((one, other) => one.from - other.from)) {
    if (mayMove(kind, knots)) continue;
    const last = closed.at(-1);
    if (last !== undefined && last.to >= from) {
      closed[closed.length - 1] = { from: last.from, to: Math.max(last.to, to) };
    } else closed.push({ from, to });
  }
  return closed;
};
