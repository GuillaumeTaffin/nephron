import type { Position } from "./position.ts";

const rad = (degrees: number): number => (degrees * Math.PI) / 180;

/** In nautical miles, along the great circle. */
export const distance = (from: Position, to: Position): number => {
  const [a, b] = [rad(from.north), rad(to.north)];
  const half =
    Math.sin((b - a) / 2) ** 2 +
    Math.cos(a) * Math.cos(b) * Math.sin(rad(to.east - from.east) / 2) ** 2;
  return 2 * 3440.065 * Math.asin(Math.sqrt(half));
};

/** The course to steer at the start, from 0 to 360. */
export const bearing = (from: Position, to: Position): number => {
  const [a, b, east] = [rad(from.north), rad(to.north), rad(to.east - from.east)];
  const y = Math.sin(east) * Math.cos(b);
  const x = Math.cos(a) * Math.sin(b) - Math.sin(a) * Math.cos(b) * Math.cos(east);
  return ((Math.atan2(y, x) * 180) / Math.PI + 360) % 360;
};

const points = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"] as const;

export const pointOf = (course: number): string => points[Math.round(course / 45) % 8] ?? "N";

/** Minutes until a ship is there. A ship that lies still never is. */
export const minutesTo = (miles: number, knots: number): number =>
  knots > 0 ? Math.round((miles / knots) * 60) : Number.POSITIVE_INFINITY;
