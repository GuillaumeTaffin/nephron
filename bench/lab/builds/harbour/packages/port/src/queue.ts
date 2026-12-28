import type { Kind } from "./ship.ts";
import { lasting } from "./clock.ts";

export type Waiting = {
  readonly ship: string;
  readonly kind: Kind;
  readonly since: number;
  /** A sick person, a leak, engines that stop: before all others. */
  readonly urgent?: true;
};

/** Ferries and cruise ships keep a timetable. */
const ranks: Readonly<Record<Kind, number>> = {
  tug: 0,
  ferry: 1,
  cruise: 1,
  container: 2,
  tanker: 3,
  bulk: 3,
};

/** A ship gains one rank for each twelve hours that it waits, so that none waits for ever. */
export const rankOf = (waiting: Waiting, now: number): number =>
  waiting.urgent === true
    ? -1
    : Math.max(0, ranks[waiting.kind] - Math.floor((now - waiting.since) / 720));

export const queueOf = (ships: readonly Waiting[], now: number): readonly Waiting[] =>
  ships.toSorted((one, other) => rankOf(one, now) - rankOf(other, now) || one.since - other.since);

export const waitingLine = (waiting: Waiting, now: number): string =>
  `${waiting.ship} has waited ${lasting(now - waiting.since)}`;
