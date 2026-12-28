import { describe, expect, it } from "vite-plus/test";
import { flagMeaning, fromMorse, morse } from "./signal.ts";

describe("the signal lamp", () => {
  it.each([
    ["SOS", "··· --- ···"],
    ["Alma", "·- ·-·· -- ·-"],
    ["go on", "--· --- / --- -·"],
  ])("sends %j", (text, signal) => {
    expect(morse(text)).toBe(signal);
    expect(fromMorse(signal)).toBe(text.toUpperCase());
  });
  it("sends each letter in its own way", () => {
    const all = [..."ABCDEFGHIJKLMNOPQRSTUVWXYZ"];
    expect(new Set(all.map(morse)).size).toBe(26);
    expect(all.map((letter) => fromMorse(morse(letter)))).toEqual(all);
  });
  it("reads a question mark where it cannot tell", () => {
    expect(fromMorse("··· ------ ···")).toBe("S?S");
  });
});

it.each([
  ["G", "I want a pilot"],
  ["h", "Pilot on board"],
  ["O", "Man overboard"],
  ["X", null],
  ["", null],
])("knows the flag %j", (flag, meaning) => {
  expect(flagMeaning(flag)).toBe(meaning);
});
