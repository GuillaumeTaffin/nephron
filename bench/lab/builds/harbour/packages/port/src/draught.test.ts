import { expect, it } from "vite-plus/test";
import { depthFor, squat, tideFor } from "./draught.ts";
import type { Ship } from "./ship.ts";

const alma: Ship = {
  id: "alma",
  name: "Alma",
  flag: "NO",
  kind: "tanker",
  length: 183,
  draught: 10,
};

it.each([
  ["channel", 0, 11.2],
  ["channel", 10, 12],
  ["basin", 0, 11],
  ["basin", 5, 11.2],
  ["berth", 0, 10.5],
] as const)("asks for water in the %s at %d knots: %d m", (place, knots, depth) => {
  expect(depthFor(alma, place, knots)).toBe(depth);
});

it("needs the tide only where the ground is too high", () => {
  expect(tideFor(alma, "channel", 9)).toBe(2.2);
  expect(tideFor(alma, "channel", 11.2)).toBe(0);
  expect(tideFor(alma, "channel", 20)).toBe(0);
});

it("sinks four times as much at twice the speed", () => {
  expect(squat(12)).toBeCloseTo(4 * squat(6), 10);
  expect(squat(0)).toBe(0);
});
