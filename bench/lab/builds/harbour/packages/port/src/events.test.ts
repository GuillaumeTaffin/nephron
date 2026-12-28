import { describe, expect, it } from "vite-plus/test";
import { after, atBerth, emptyPort, openOrders, type Happening, portOf } from "./events.ts";

const guard = { by: "Ines", desk: "gate" };
const mast = { by: "radar" };

const events: readonly Happening[] = [
  {
    at: 10,
    source: mast,
    _tag: "Announced",
    call: "c1",
    ship: "alma",
    name: "Alma",
    kind: "tanker",
    from: "Bergen",
  },
  {
    at: 20,
    source: guard,
    _tag: "Ordered",
    call: "c1",
    order: "o1",
    service: "pilot",
    note: "at buoy 9",
  },
  { at: 25, source: guard, _tag: "Ordered", call: "c1", order: "o2", service: "tug", note: "two" },
  {
    at: 30,
    source: mast,
    _tag: "Announced",
    call: "c2",
    ship: "selma",
    name: "Selma",
    kind: "ferry",
    from: "Kiel",
  },
  { at: 40, source: { by: "Berit" }, _tag: "Done", order: "o1", report: "on board" },
  { at: 45, source: { by: "tugs" }, _tag: "Refused", order: "o2", why: "all are out" },
  { at: 50, source: mast, _tag: "Moored", call: "c1", berth: "O1" },
  { at: 55, source: mast, _tag: "Moored", call: "c2", berth: "F1" },
  { at: 60, source: guard, _tag: "Noted", call: "c1", text: "oil on the deck", about: ["o1"] },
  {
    at: 70,
    source: guard,
    _tag: "Shifted",
    call: "c1",
    from: "O1",
    to: "O2",
    why: "a crane is broken",
  },
  { at: 80, source: mast, _tag: "Sailed", call: "c2", to: "Oslo" },
];

describe("a port made of events", () => {
  const port = portOf(events);
  it("knows each call", () => {
    expect(port.calls.map(({ id, state, berth }) => [id, state, berth])).toEqual([
      ["c1", "moored", "O2"],
      ["c2", "sailed", null],
    ]);
  });
  it("knows what became of each order", () => {
    expect(port.calls[0]?.orders).toEqual([
      { id: "o1", service: "pilot", note: "at buoy 9", state: "done", answer: "on board" },
      { id: "o2", service: "tug", note: "two", state: "refused", answer: "all are out" },
    ]);
  });
  it("keeps the notes with who wrote them", () => {
    expect(port.calls[0]?.notes).toEqual([{ by: "Ines", text: "oil on the deck" }]);
  });
  it("has the time of its last event", () => {
    expect(port.at).toBe(80);
    expect(emptyPort.at).toBe(0);
  });
  it.each([
    [0, 0],
    [2, 1],
    [3, 2],
    [5, 1],
    [6, 0],
  ])("after %d events has %d open orders", (count, open) => {
    expect(openOrders(portOf(events.slice(0, count)))).toHaveLength(open);
  });
  it("knows who lies at a berth", () => {
    expect(atBerth(port, "O2")?.name).toBe("Alma");
    expect(atBerth(port, "O1")).toBeNull();
    expect(atBerth(port, "F1")).toBeNull();
  });
});

describe("an event that fits nothing", () => {
  const port = portOf(events);
  it.each([
    { at: 90, source: mast, _tag: "Moored", call: "c9", berth: "K1" },
    { at: 90, source: mast, _tag: "Sailed", call: "c9", to: "Riga" },
    { at: 90, source: guard, _tag: "Shifted", call: "c1", from: "O1", to: "K1" },
    { at: 90, source: guard, _tag: "Noted", call: "c9", text: "who is this?" },
    { at: 90, source: guard, _tag: "Done", order: "o9", report: "nothing to do" },
    { at: 90, source: guard, _tag: "Refused", order: "o9", why: "no such order" },
  ] as const satisfies readonly Happening[])("changes no call: $_tag", (event) => {
    expect(after(port, event).calls).toEqual(port.calls);
  });
  it("does not announce a call twice", () => {
    const [first] = events;
    if (first !== undefined) expect(after(port, first).calls).toEqual(port.calls);
  });
});
