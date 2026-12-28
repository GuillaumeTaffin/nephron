import { describe, expect, it } from "vite-plus/test";
import { berthsFor, refusalsOf } from "./berth.ts";
import { berths, ships } from "./examples.ts";

describe("a berth", () => {
  it.each([
    ["alma", "K1", ["wrong kind"]],
    ["alma", "K2", ["too deep", "wrong kind"]],
    ["alma", "O1", []],
    ["northern-star", "K1", []],
    ["northern-star", "K2", ["too long", "too deep"]],
    ["northern-star", "O1", ["too long", "too deep", "wrong kind"]],
    ["selma", "F1", []],
    ["selma", "K2", ["wrong kind"]],
  ] as const)("says to %s at %s: %j", (id, berth, refusals) => {
    expect(refusalsOf(berths[berth], ships[id])).toEqual(refusals);
  });
});

it.each([
  ["alma", ["O1", "O2"]],
  ["northern-star", ["K1"]],
  ["kestrel", ["K2", "K1"]],
  ["selma", ["F1"]],
] as const)("offers %s the tightest berth first: %j", (id, offered) => {
  expect(berthsFor(Object.values(berths), ships[id]).map((berth) => berth.id)).toEqual(offered);
});
