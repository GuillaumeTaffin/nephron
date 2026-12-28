import { describe, expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { queueOf, rankOf, type Waiting, waitingLine } from "./queue.ts";

const now = at("Tue 12:00");
const ships: readonly Waiting[] = [
  { ship: "grain-9", kind: "bulk", since: at("Mon 22:00") },
  { ship: "alma", kind: "tanker", since: at("Tue 06:00") },
  { ship: "kestrel", kind: "container", since: at("Tue 08:00") },
  { ship: "selma", kind: "ferry", since: at("Tue 11:50") },
  { ship: "little-auk", kind: "tug", since: at("Tue 11:58") },
];

describe("the queue at the roads", () => {
  it("lets tugs and ferries in first", () => {
    expect(queueOf(ships, now).map((waiting) => waiting.ship)).toEqual([
      "little-auk",
      "selma",
      "grain-9",
      "kestrel",
      "alma",
    ]);
  });
  it("lets an urgent ship in before all others", () => {
    const urgent: Waiting = { ship: "vega", kind: "bulk", since: now, urgent: true };
    expect(queueOf([...ships, urgent], now)[0]).toBe(urgent);
  });
  it.each([
    ["Tue 12:00", 3],
    ["Mon 23:59", 2],
    ["Mon 12:00", 1],
    ["Mon 00:00", 0],
  ])("gives a bulk ship that waits since %s the rank %d", (since, rank) => {
    expect(rankOf({ ship: "grain-9", kind: "bulk", since: at(since) }, now)).toBe(rank);
  });
  it("leaves the list it is given as it was", () => {
    const before = [...ships];
    queueOf(ships, now);
    expect(ships).toEqual(before);
  });
  it("says how long a ship has waited", () => {
    expect(waitingLine({ ship: "alma", kind: "tanker", since: at("Tue 06:00") }, now)).toBe(
      "alma has waited 6 h",
    );
  });
});
