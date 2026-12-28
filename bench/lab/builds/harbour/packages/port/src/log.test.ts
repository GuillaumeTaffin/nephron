import { describe, expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { type Happening, portOf } from "./events.ts";
import { lineOf, since } from "./log.ts";

const ines = { by: "Ines", desk: "gate" };
const radar = { by: "radar" };

const events: readonly Happening[] = [
  {
    at: at("Mon 06:00"),
    source: radar,
    _tag: "Announced",
    call: "c1",
    ship: "alma",
    name: "Alma",
    kind: "tanker",
    from: "Bergen",
  },
  {
    at: at("Mon 06:10"),
    source: ines,
    _tag: "Ordered",
    call: "c1",
    order: "o1",
    service: "pilot",
    note: "at buoy 9",
  },
  { at: at("Mon 07:00"), source: { by: "Berit" }, _tag: "Done", order: "o1", report: "on board" },
  { at: at("Mon 07:05"), source: { by: "Olu" }, _tag: "Refused", order: "o1", why: "taken" },
  { at: at("Mon 08:00"), source: radar, _tag: "Moored", call: "c1", berth: "O1" },
  {
    at: at("Mon 09:00"),
    source: ines,
    _tag: "Shifted",
    call: "c1",
    from: "O1",
    to: "O2",
    why: "a broken crane",
  },
  { at: at("Mon 09:30"), source: ines, _tag: "Shifted", call: "c1", from: "O2", to: "O1" },
  { at: at("Mon 10:00"), source: ines, _tag: "Noted", call: "c1", text: "oil on the deck" },
  { at: at("Tue 05:00"), source: radar, _tag: "Sailed", call: "c1", to: "Oslo" },
  { at: at("Tue 05:10"), source: radar, _tag: "Sailed", call: "c7", to: "Riga" },
  { at: at("Tue 05:20"), source: ines, _tag: "Done", order: "o9", report: "nothing" },
];
const port = portOf(events);

describe("a page of the watch book", () => {
  it.each([
    [0, "Mon 06:00", "radar", "Alma is on its way from Bergen"],
    [1, "Mon 06:10", "Ines (gate)", "Alma asks for a pilot: at buoy 9"],
    [2, "Mon 07:00", "Berit", "Done, the pilot of Alma: on board"],
    [3, "Mon 07:05", "Olu", "Refused, the pilot of Alma: taken"],
    [4, "Mon 08:00", "radar", "Alma lies at O1"],
    [5, "Mon 09:00", "Ines (gate)", "Alma moved from O1 to O2: a broken crane"],
    [6, "Mon 09:30", "Ines (gate)", "Alma moved from O2 to O1"],
    [7, "Mon 10:00", "Ines (gate)", "Alma: oil on the deck"],
    [8, "Tue 05:00", "radar", "Alma sailed for Oslo"],
    [9, "Tue 05:10", "radar", "call c7 sailed for Riga"],
    [10, "Tue 05:20", "Ines (gate)", "Done, order o9: nothing"],
  ])("tells event %d: %s, %s: %s", (index, moment, by, text) => {
    const event = events[index];
    if (event !== undefined) expect(lineOf(port, event)).toMatchObject({ at: moment, by, text });
  });
  it("leads from a line to the call it is about", () => {
    const calls = events.map((event) => lineOf(port, event).call);
    expect(calls).toEqual([...Array.from({ length: 9 }, () => "c1"), "c7", null]);
  });
});

describe("what a person has not seen", () => {
  it("is all after they left, without their own", () => {
    const missed = since(events, at("Mon 08:30"), "Ines").map((event) => event._tag);
    expect(missed).toEqual(["Sailed", "Sailed"]);
  });
  it("is nothing when nothing happened", () => {
    expect(since(events, at("Wed 00:00"), "Ines")).toEqual([]);
  });
});
