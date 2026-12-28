import { expect, it } from "vite-plus/test";
import { flagOf, spoken } from "./callsign.ts";

it.each([
  ["LAZQ", "Lima Alfa Zulu Quebec"],
  ["oxgn2", "Oscar X-ray Golf November Two"],
  ["", ""],
])("says %j", (sign, words) => {
  expect(spoken(sign)).toBe(words);
});

it.each([
  ["LAZQ", "NO"],
  ["OXGN2", "DK"],
  ["PBKZ", "NL"],
  ["DFCW", "DE"],
  ["MABC", "GB"],
  ["svab", "GR"],
  ["LZAA", null],
  ["", null],
])("knows the flag of %j", (sign, flag) => {
  expect(flagOf(sign)).toBe(flag);
});
