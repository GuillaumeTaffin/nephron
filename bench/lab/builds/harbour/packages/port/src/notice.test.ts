import { describe, expect, it } from "vite-plus/test";
import { headlineOf, shortened } from "./notice.ts";

describe("the board at the gate", () => {
  it("has room for 64 letters", () => {
    const ferries = "Fog over the outer roads: ferries to Föhr sail every second hour";
    expect(ferries).toHaveLength(64);
    expect(headlineOf(ferries)).toBe(ferries);
    expect(headlineOf(`${ferries} today`)).toBe(`${ferries}…`);
  });
  it.each(["   \n\n", "* * *"])("says no more than “Notice” for %j", (nothing) => {
    expect(headlineOf(nothing)).toBe("Notice");
  });
  it.each([
    ["a list", "1. Tugs first\n2. Ferries after them", "Tugs first"],
    [
      "a quotation",
      "> Master of the Selma: call the office",
      "Master of the Selma: call the office",
    ],
    ["an underlined title", "Depth at K2\n===========\n\n9.5 metres", "Depth at K2"],
    ["a web address", "<https://example.com/lock>", "https://example.com/lock"],
    ["a word that no longer holds", "Lock 3 is ~~shut~~ open", "Lock 3 is shut open"],
    ["code", "    VHF 16\n    VHF 12", "VHF 16"],
  ])("needs one line only of %s", (_, notice, line) => {
    expect(headlineOf(notice)).toBe(line);
  });
});

describe("a text for a narrow sign", () => {
  it.each([
    [40, "Mind the step; the quay is wet"],
    [20, "Mind the step; the…"],
    [16, "Mind the step…"],
  ])("of %d letters", (room, sign) => {
    expect(shortened("Mind the step; the quay is wet", room)).toBe(sign);
  });
});
