import { expect, it } from "vite-plus/test";
import { positionOf, positionText } from "./position.ts";

it.each([
  ["53°32.4'N 009°58.8'E", 53.54, 9.98],
  ["00°00.0'N 000°00.0'E", 0, 0],
  ["33°51.6'S 151°12.6'E", -33.86, 151.21],
  ["40°42.0'N 074°00.6'W", 40.7, -74.01],
])("reads and writes %s", (text, north, east) => {
  const position = positionOf(text);
  expect(position?.north).toBeCloseTo(north, 6);
  expect(position?.east).toBeCloseTo(east, 6);
  if (position !== null) expect(positionText(position)).toBe(text);
});

it.each([
  "",
  "53.54 9.98",
  "53°32.4'N",
  "53°60.0'N 009°58.8'E",
  "91°00.0'N 009°58.8'E",
  "53°32.4'E 009°58.8'N",
  "53°32.4'N 181°00.0'E",
])("refuses %j", (text) => {
  expect(positionOf(text)).toBeNull();
});

it("rounds up into the next degree", () => {
  expect(positionText({ north: 9.99999, east: -9.99999 })).toBe("10°00.0'N 010°00.0'W");
});
