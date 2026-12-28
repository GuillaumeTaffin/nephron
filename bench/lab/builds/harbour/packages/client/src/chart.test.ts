import { expect, it } from "vite-plus/test";
import { pointsOf } from "./chart.ts";

const turns = [
  { at: 0, height: 1 },
  { at: 360, height: 4 },
];

it("draws a point for each step", () => {
  expect(pointsOf(turns, 180)).toEqual([
    [0, 1],
    [180, 2.5],
    [360, 4],
  ]);
});

it("ends before the last turn when the steps do not fit", () => {
  expect(pointsOf(turns, 250).map(([moment]) => moment)).toEqual([0, 250]);
});

it("draws nothing without a tide", () => {
  expect(pointsOf([], 10)).toEqual([]);
});
