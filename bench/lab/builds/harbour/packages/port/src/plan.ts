import { overlaps, type Span } from "./clock.ts";

/** A ship at a berth, from its first line to its last. */
export type Stay = Span & { readonly ship: string; readonly berth: string };

export type Clash = { readonly berth: string; readonly ships: readonly [string, string] };

const inOrder = (one: Stay, other: Stay): number =>
  one.from - other.from || one.to - other.to || one.ship.localeCompare(other.ship);

/** Two ships at one berth at once. Each pair is named once, the earlier ship first. */
export const clashesOf = (stays: readonly Stay[]): readonly Clash[] => {
  const sorted = stays.toSorted(inOrder);
  return sorted.flatMap((stay, index) =>
    sorted
      .slice(index + 1)
      .filter((later) => later.berth === stay.berth && overlaps(stay, later))
      .map((later): Clash => ({ berth: stay.berth, ships: [stay.ship, later.ship] })),
  );
};

/** Moves each stay back until its berth is free, in the order of arrival. */
export const settled = (stays: readonly Stay[]): readonly Stay[] => {
  const freeAt = new Map<string, number>();
  return stays.toSorted(inOrder).map((stay) => {
    const from = Math.max(stay.from, freeAt.get(stay.berth) ?? stay.from);
    const moved = { ...stay, from, to: from + stay.to - stay.from };
    freeAt.set(stay.berth, moved.to);
    return moved;
  });
};

/** Which part of the time a berth is taken, from 0 to 1. */
export const useOf = (stays: readonly Stay[], berth: string, span: Span): number => {
  const taken = stays
    .filter((stay) => stay.berth === berth && overlaps(stay, span))
    .reduce((sum, stay) => sum + Math.min(stay.to, span.to) - Math.max(stay.from, span.from), 0);
  return taken / (span.to - span.from);
};
