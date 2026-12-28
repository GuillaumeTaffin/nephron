import { describe, expect, it } from "vite-plus/test";
import { ships } from "./examples.ts";
import { discountOf, duesOf } from "./tariff.ts";

describe("the dues of a stay", () => {
  it.each([
    [30, 62_160],
    [1440, 62_160],
    [1441, 124_320],
    [3000, 186_480],
  ])("for %d minutes are %d cents: each day begun counts", (minutes, cents) => {
    expect(duesOf(ships.kestrel, minutes)).toHaveLength(1);
    expect(duesOf(ships.kestrel, minutes)[0]?.cents).toBe(cents);
  });
  it("say what they are for", () => {
    expect(duesOf(ships.alma, 750, 6)).toEqual([
      { what: "Berth, 183 m, 12 h 30", cents: 93_330 },
      { what: "Discount, call 6", cents: -4667 },
      { what: "Fire watch", cents: 85_000 },
    ]);
  });
});

it.each([
  [1, 0],
  [4, 0],
  [5, 0.05],
  [19, 0.05],
  [20, 0.15],
])("at call %d the discount is %d", (calls, share) => {
  expect(discountOf(calls)).toBe(share);
});
