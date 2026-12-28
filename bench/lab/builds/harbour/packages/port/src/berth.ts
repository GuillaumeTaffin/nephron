import type { Kind, Ship } from "./ship.ts";

export type Berth = {
  readonly id: string;
  readonly quay: string;
  readonly length: number;
  readonly depth: number;
  readonly takes: readonly Kind[];
};

export type Refusal = "too long" | "too deep" | "wrong kind";

/** Bow and stern need room for the lines. */
const lines = 1.1;

export const refusalsOf = (berth: Berth, ship: Ship): readonly Refusal[] => [
  ...(ship.length * lines > berth.length ? (["too long"] as const) : []),
  ...(ship.draught * 1.05 > berth.depth ? (["too deep"] as const) : []),
  ...(berth.takes.includes(ship.kind) ? [] : (["wrong kind"] as const)),
];

/** The berths that take the ship, the tightest first, so that the long ones stay free. */
export const berthsFor = (berths: readonly Berth[], ship: Ship): readonly Berth[] =>
  berths
    .filter((berth) => refusalsOf(berth, ship).length === 0)
    .toSorted((one, other) => one.length - other.length || one.id.localeCompare(other.id));
