import type { Ship } from "./ship.ts";

/** What has to stay between the keel and the ground, by the way the ship is on. */
const margins = { channel: 0.12, basin: 0.1, berth: 0.05 } as const;
export type Place = keyof typeof margins;

/** A ship sinks deeper when it is fast: Barrass, for open water. */
export const squat = (knots: number, block = 0.8): number => (block * knots ** 2) / 100;

export const depthFor = (ship: Ship, place: Place, knots = 0): number =>
  Math.round((ship.draught * (1 + margins[place]) + squat(knots)) * 100) / 100;

/** How high the tide has to be, over a ground at this depth. Zero: at any time. */
export const tideFor = (ship: Ship, place: Place, depth: number, knots = 0): number =>
  Math.max(0, Math.round((depthFor(ship, place, knots) - depth) * 100) / 100);
