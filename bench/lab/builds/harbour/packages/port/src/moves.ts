import { lasting } from "./clock.ts";

/** What the cranes of a berth do for one ship. */
export type Work = { readonly on: number; readonly off: number; readonly cranes: number };

/** Boxes that one crane moves in an hour, less when cranes stand side by side. */
const pace = 28;
const together = 0.92;

export const minutesFor = ({ on, off, cranes }: Work): number => {
  if (cranes < 1) throw new Error("No crane, no work");
  const eachHour = pace * cranes * together ** (cranes - 1);
  return Math.ceil(((on + off) / eachHour) * 60);
};

/** The fewest cranes that are done in time, or null when even the most are not. */
export const cranesFor = (on: number, off: number, minutes: number, most = 6): number | null => {
  for (let cranes = 1; cranes <= most; cranes += 1) {
    if (minutesFor({ on, off, cranes }) <= minutes) return cranes;
  }
  return null;
};

export const workLine = (work: Work): string =>
  `${work.on} on, ${work.off} off, ${work.cranes} cranes: ${lasting(minutesFor(work))}`;
