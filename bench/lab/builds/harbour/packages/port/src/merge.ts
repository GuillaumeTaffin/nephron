import type { Stay } from "./plan.ts";

/** What two planners made of one plan. A stay that both changed in two ways is told, not guessed. */
export type Merged = { readonly stays: readonly Stay[]; readonly both: readonly string[] };

const byShip = (stays: readonly Stay[]): ReadonlyMap<string, Stay> =>
  new Map(stays.map((stay) => [stay.ship, stay]));

const isSame = (one: Stay | undefined, other: Stay | undefined): boolean =>
  one === other ||
  (one !== undefined &&
    other !== undefined &&
    one.berth === other.berth &&
    one.from === other.from &&
    one.to === other.to);

export const mergedPlan = (
  base: readonly Stay[],
  mine: readonly Stay[],
  theirs: readonly Stay[],
): Merged => {
  const [was, ours, others] = [byShip(base), byShip(mine), byShip(theirs)];
  const both: string[] = [];
  const stays: Stay[] = [];
  for (const ship of new Set([...was.keys(), ...ours.keys(), ...others.keys()])) {
    const [before, my, their] = [was.get(ship), ours.get(ship), others.get(ship)];
    if (!isSame(before, my) && !isSame(before, their) && !isSame(my, their)) both.push(ship);
    const kept = isSame(before, my) ? their : my;
    if (kept !== undefined) stays.push(kept);
  }
  return { stays, both };
};
