import { describe, expect, it } from "vite-plus/test";
import { countriesOf, isSamePlate, plain } from "./plate.ts";

describe("a number plate", () => {
  it.each([
    ["HH-AB 123", ["D"]],
    ["b-x 7", ["D"]],
    ["M-OT 2024E", ["D"]],
    ["GZ-123-B", ["NL"]],
    ["12-ABC-3", ["NL"]],
    ["AB 12 345", ["DK"]],
    ["EL 12345", ["N"]],
    ["  EL 12345 ", ["N"]],
    ["EL 1234", []],
    ["AAA-BBB-CC", []],
    ["", []],
  ])("%j is from %j", (plate, countries) => {
    expect(countriesOf(plate)).toEqual(countries);
  });
  it.each([
    ["HH-AB 123", "HHAB123"],
    ["hh ab 123", "HHAB123"],
    ["GZ-123-B", "GZ123B"],
    ["", ""],
  ])("%j is written %j", (plate, text) => {
    expect(plain(plate)).toBe(text);
  });
  it("is the same however it is written", () => {
    expect(isSamePlate("HH-AB 123", "hhab123")).toBe(true);
    expect(isSamePlate("HH-AB 123", "HH-AB 124")).toBe(false);
  });
});
