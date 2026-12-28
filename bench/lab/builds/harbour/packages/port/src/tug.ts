import { depthFor } from "./draught.ts";
import type { Ship } from "./ship.ts";
import { beaufort } from "./weather.ts";

/** How many tugs a ship asks for: by its length, one more in much wind, one more in little water. */
export const tugsFor = (ship: Ship, knots: number, depth: number): number => {
  if (ship.kind === "tug" || ship.length < 100) return 0;
  const byLength = ship.length < 160 ? 1 : ship.length < 300 ? 2 : 3;
  const wind = beaufort(knots) >= 5 ? 1 : 0;
  const shallow = depth < depthFor(ship, "basin") + 1 ? 1 : 0;
  return byLength + wind + shallow;
};

/** Gives tugs to the ships in their order, until there are no more. */
export const shared = (
  asked: readonly (readonly [string, number])[],
  tugs: number,
): ReadonlyMap<string, number> => {
  let left = tugs;
  const given = new Map<string, number>();
  for (const [ship, wanted] of asked) {
    if (wanted > left) break;
    given.set(ship, wanted);
    left -= wanted;
  }
  return given;
};
