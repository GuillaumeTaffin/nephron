import { overlaps, type Span } from "./clock.ts";
import type { Ship } from "./ship.ts";

export type Pilot = {
  readonly name: string;
  /** The longest ship that the licence allows. */
  readonly upTo: number;
  readonly on: Span;
};

export type Job = Span & { readonly ship: Ship };

/** Small ships and ferries that know the way come in alone. */
export const needsPilot = (ship: Ship): boolean =>
  ship.kind !== "tug" && ship.length >= (ship.kind === "ferry" ? 200 : 90);

/** Each job gets the pilot with the smallest licence that is enough. Null: nobody is free. */
export const assigned = (
  jobs: readonly Job[],
  pilots: readonly Pilot[],
): ReadonlyMap<string, string | null> => {
  const taken: { readonly pilot: string; readonly job: Span }[] = [];
  const result = new Map<string, string | null>();
  for (const job of jobs.toSorted((one, other) => one.from - other.from)) {
    if (!needsPilot(job.ship)) continue;
    const free = pilots
      .filter(({ upTo, on }) => upTo >= job.ship.length && on.from <= job.from && on.to >= job.to)
      .filter(
        ({ name }) => !taken.some((other) => other.pilot === name && overlaps(other.job, job)),
      )
      .toSorted((one, other) => one.upTo - other.upTo)[0];
    if (free !== undefined) taken.push({ pilot: free.name, job });
    result.set(job.ship.id, free?.name ?? null);
  }
  return result;
};
