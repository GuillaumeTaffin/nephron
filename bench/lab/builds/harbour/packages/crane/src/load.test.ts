import { expect, it } from "vite-plus/test";
import { mayLift, mostAt } from "./load.ts";

it.each([
  [0, 60],
  [20, 60],
  [20.1, 50],
  [40, 38],
  [50, 25],
  [51, 0],
])("at %d m a crane lifts at most %d t", (metres, tonnes) => {
  expect(mostAt(metres)).toBe(tonnes);
});

it.each([
  [38, 40, 10, true],
  [38.1, 40, 10, false],
  [38, 40, 25, false],
  [28.5, 40, 25, true],
  [1, 20, 40, false],
  [0, 20, 0, false],
  [1, 60, 0, false],
])("with %d t at %d m in %d knots may lift: %s", (tonnes, metres, knots, may) => {
  expect(mayLift(tonnes, metres, knots)).toBe(may);
});
