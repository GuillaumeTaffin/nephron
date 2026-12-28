import { describe, expect, it } from "vite-plus/test";
import { at, lasting, minutesOf, overlaps, shown, week } from "./clock.ts";

describe("moments of the week", () => {
  it.each([
    ["Mon 00:00", 0],
    ["Mon 06:40", 400],
    ["Tue 00:00", 1440],
    ["Sun 23:59", week - 1],
  ])("reads %j", (text, minutes) => {
    expect(minutesOf(text)).toBe(minutes);
    expect(shown(minutes)).toBe(text);
  });
  it.each(["", "Mon", "Mon 6:40", "Mon 24:00", "Mon 12:60", "Lun 06:40"])(
    "takes %j for no moment",
    (text) => {
      expect(minutesOf(text)).toBeNull();
    },
  );
  it("goes round at the end of the week", () => {
    expect(shown(week + 5)).toBe("Mon 00:05");
    expect(shown(-60)).toBe("Sun 23:00");
  });
  it("throws for a wrong moment in code", () => {
    expect(() => at("noon")).toThrow('No moment of the week: "noon"');
  });
});

it.each([
  [0, "0 min"],
  [45, "45 min"],
  [60, "1 h"],
  [125, "2 h 05"],
])("says that %d minutes last %s", (minutes, text) => {
  expect(lasting(minutes)).toBe(text);
});

it("lets one stay begin when another ends", () => {
  expect(overlaps({ from: 0, to: 60 }, { from: 60, to: 90 })).toBe(false);
  expect(overlaps({ from: 0, to: 61 }, { from: 60, to: 90 })).toBe(true);
});
