import { describe, expect, it } from "vite-plus/test";
import { gateSays, isOpen } from "./gate.ts";

const day = { from: 6, to: 20 };
const night = { from: 22, to: 5 };

describe("the hours of a gate", () => {
  it.each([
    [5.9, false],
    [6, true],
    [12, true],
    [19.9, true],
    [20, false],
    [23, false],
  ])("by day, at %d: %s", (hour, open) => {
    expect(isOpen(day, hour)).toBe(open);
  });
  it.each([
    [21.9, false],
    [22, true],
    [0, true],
    [4.9, true],
    [5, false],
    [12, false],
  ])("over midnight, at %d: %s", (hour, open) => {
    expect(isOpen(night, hour)).toBe(open);
  });
  it("never come when they are empty", () => {
    expect(isOpen({ from: 8, to: 8 }, 8)).toBe(false);
  });
});

describe("the lamp at the gate", () => {
  const plates = ["HH-AB 123", "EL 12345"];
  it.each([
    ["HH-AB 123", 12, "open"],
    ["hhab123", 12, "open"],
    ["HH-AB 123", 21, "closed now"],
    ["EL 12345", 6, "open"],
    ["EL 12346", 12, "not on the list"],
    ["EL 12346", 21, "not on the list"],
    ["", 12, "not on the list"],
  ])("to %j at %d is: %s", (plate, hour, answer) => {
    expect(gateSays(plate, plates, day, hour)).toBe(answer);
  });
  it("is no for everybody while the list is empty", () => {
    expect(gateSays("HH-AB 123", [], day, 12)).toBe("not on the list");
  });
});
