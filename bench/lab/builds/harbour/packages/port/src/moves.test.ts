import { expect, it } from "vite-plus/test";
import { cranesFor, minutesFor, workLine } from "./moves.ts";

it.each([
  [28, 0, 1, 60],
  [14, 14, 1, 60],
  [280, 280, 1, 1200],
  [280, 280, 2, 653],
  [280, 280, 4, 386],
  [0, 0, 3, 0],
])("puts %d on and takes %d off with %d cranes in %d minutes", (on, off, cranes, minutes) => {
  expect(minutesFor({ on, off, cranes })).toBe(minutes);
});

it("does nothing without a crane", () => {
  expect(() => minutesFor({ on: 1, off: 0, cranes: 0 })).toThrow("No crane, no work");
});

it.each([
  [1200, 1],
  [1199, 2],
  [400, 4],
  [100, null],
])("within %d minutes needs %s cranes", (minutes, cranes) => {
  expect(cranesFor(280, 280, minutes)).toBe(cranes);
});

it("is told in one line", () => {
  expect(workLine({ on: 280, off: 280, cranes: 2 })).toBe("280 on, 280 off, 2 cranes: 10 h 53");
});
