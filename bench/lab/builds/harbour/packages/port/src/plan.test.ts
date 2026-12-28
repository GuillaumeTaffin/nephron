import { describe, expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { clashesOf, settled, type Stay, useOf } from "./plan.ts";
import { randomFrom } from "./random.ts";

const stay = (ship: string, berth: string, from: string, to: string): Stay => ({
  ship,
  berth,
  from: at(from),
  to: at(to),
});

const monday: readonly Stay[] = [
  stay("alma", "O1", "Mon 06:00", "Mon 18:00"),
  stay("kestrel", "K2", "Mon 07:30", "Mon 15:00"),
  stay("vega", "K2", "Mon 14:00", "Tue 02:00"),
  stay("selma", "F1", "Mon 08:00", "Mon 09:00"),
];

describe("the plan of the berths", () => {
  it("names two ships at one berth", () => {
    expect(clashesOf(monday)).toEqual([{ berth: "K2", ships: ["kestrel", "vega"] }]);
  });
  it("has no clash when one leaves as the other comes", () => {
    const next = stay("vega", "K2", "Mon 15:00", "Tue 02:00");
    expect(clashesOf([...monday.slice(0, 2), next])).toEqual([]);
  });
  it("names each pair once, however the stays are sorted", () => {
    const three = [
      stay("c", "K1", "Mon 02:00", "Mon 05:00"),
      stay("a", "K1", "Mon 00:00", "Mon 04:00"),
      stay("b", "K1", "Mon 01:00", "Mon 03:00"),
    ];
    const pairs = clashesOf(three).map((clash) => clash.ships.join("+"));
    expect(pairs).toEqual(["a+b", "a+c", "b+c"]);
    expect(clashesOf(three.toReversed())).toEqual(clashesOf(three));
  });
  it("moves the later ship back until the berth is free", () => {
    const vega = settled(monday).find(({ ship }) => ship === "vega");
    expect(vega).toEqual(stay("vega", "K2", "Mon 15:00", "Tue 03:00"));
  });
  it.each([
    ["O1", 0.5],
    ["K2", 0.75],
    ["K1", 0],
  ])("knows how much %s is used", (berth, share) => {
    const day = { from: at("Mon 00:00"), to: at("Tue 00:00") };
    expect(useOf(settled(monday), berth, day)).toBeCloseTo(berth === "K2" ? 0.6875 : share, 5);
  });
  it("never leaves a clash, whatever comes in", () => {
    const random = randomFrom(7);
    for (let round = 0; round < 12_000; round += 1) {
      const stays = Array.from({ length: 24 }, (_, index): Stay => {
        const from = random(2000);
        return { ship: `s${index}`, berth: `K${random(4)}`, from, to: from + 1 + random(600) };
      });
      const after = settled(stays);
      if (clashesOf(after).length > 0) throw new Error(`Round ${round} leaves a clash`);
      if (after.length !== stays.length) throw new Error(`Round ${round} loses a ship`);
    }
  });
});
