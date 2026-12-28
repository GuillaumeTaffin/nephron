import { describe, expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { partsOf, shiftAt, shiftLine } from "./shift.ts";

describe("the shifts of a day", () => {
  it.each([
    ["Mon 06:00", "early, Mon 06:00 to Mon 14:00"],
    ["Mon 13:59", "early, Mon 06:00 to Mon 14:00"],
    ["Mon 14:00", "late, Mon 14:00 to Mon 22:00"],
    ["Mon 23:30", "night, Mon 22:00 to Tue 06:00"],
    ["Tue 03:00", "night, Mon 22:00 to Tue 06:00"],
    ["Mon 03:00", "night, Sun 22:00 to Mon 06:00"],
  ])("at %s is %s", (moment, line) => {
    expect(shiftLine(shiftAt(at(moment)))).toBe(line);
  });
});

describe("a job", () => {
  it("within one shift is one part", () => {
    expect(partsOf({ from: at("Mon 07:00"), to: at("Mon 09:00") })).toEqual([
      { name: "early", from: at("Mon 07:00"), to: at("Mon 09:00") },
    ]);
  });
  it("over the night is handed from shift to shift", () => {
    const parts = partsOf({ from: at("Mon 12:00"), to: at("Tue 07:00") });
    expect(parts.map(shiftLine)).toEqual([
      "early, Mon 12:00 to Mon 14:00",
      "late, Mon 14:00 to Mon 22:00",
      "night, Mon 22:00 to Tue 06:00",
      "early, Tue 06:00 to Tue 07:00",
    ]);
  });
  it("that takes no time has no part", () => {
    expect(partsOf({ from: 400, to: 400 })).toEqual([]);
  });
  it("has parts that follow each other without a gap", () => {
    for (let from = 0; from < 9000; from += 1) {
      const parts = partsOf({ from, to: from + 1700 });
      expect(parts[0]?.from).toBe(from);
      expect(parts.at(-1)?.to).toBe(from + 1700);
      for (const [index, part] of parts.slice(1).entries()) {
        expect(part.from).toBe(parts[index]?.to);
      }
    }
  });
});
