import { describe, expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { beaufort, closedFor, mayMove } from "./weather.ts";

it.each([
  [0, 0],
  [3, 1],
  [10, 3],
  [16.9, 4],
  [17, 5],
  [27, 6],
  [47, 9],
  [63.9, 11],
  [64, 12],
  [120, 12],
])("gives a wind of %d knots the force %d", (knots, force) => {
  expect(beaufort(knots)).toBe(force);
});

it.each([
  ["cruise", 27, true],
  ["cruise", 28, false],
  ["ferry", 28, true],
  ["tug", 50, true],
  ["tug", 60, false],
] as const)("lets a %s move at %d knots: %s", (kind, knots, may) => {
  expect(mayMove(kind, knots)).toBe(may);
});

describe("the port in a storm", () => {
  const gusts = [
    { from: at("Mon 10:00"), to: at("Mon 12:00"), knots: 40 },
    { from: at("Mon 08:00"), to: at("Mon 10:00"), knots: 30 },
    { from: at("Mon 14:00"), to: at("Mon 15:00"), knots: 29 },
    { from: at("Mon 15:00"), to: at("Mon 20:00"), knots: 12 },
  ];
  it("is closed for a tanker in one span where gusts touch", () => {
    expect(closedFor("tanker", gusts)).toEqual([
      { from: at("Mon 08:00"), to: at("Mon 12:00") },
      { from: at("Mon 14:00"), to: at("Mon 15:00") },
    ]);
  });
  it("is open longer for a ferry, and always for a tug", () => {
    expect(closedFor("ferry", gusts)).toEqual([]);
    expect(closedFor("tug", gusts)).toEqual([]);
  });
});
