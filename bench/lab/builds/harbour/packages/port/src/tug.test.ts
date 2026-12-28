import { expect, it } from "vite-plus/test";
import { ships } from "./examples.ts";
import { shared, tugsFor } from "./tug.ts";

it.each([
  ["selma", 5, 20, 1],
  ["kestrel", 5, 20, 1],
  ["kestrel", 20, 20, 2],
  ["kestrel", 20, 10, 3],
  ["alma", 5, 20, 2],
  ["northern-star", 5, 20, 3],
  ["northern-star", 20, 17, 5],
] as const)("gives %s tugs at %d knots over %d m: %d", (id, knots, depth, tugs) => {
  expect(tugsFor(ships[id], knots, depth)).toBe(tugs);
});

it("gives none to a tug", () => {
  expect(tugsFor({ ...ships.alma, kind: "tug" }, 40, 5)).toBe(0);
});

it("lets the next ship wait when there are too few, and those behind it too", () => {
  const asked = [
    ["alma", 2],
    ["northern-star", 4],
    ["kestrel", 1],
  ] as const;
  expect([...shared(asked, 7)]).toHaveLength(3);
  expect([...shared(asked, 5)]).toEqual([["alma", 2]]);
  expect([...shared(asked, 1)]).toEqual([]);
});
