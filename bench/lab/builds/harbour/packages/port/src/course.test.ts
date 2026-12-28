import { expect, it } from "vite-plus/test";
import { bearing, distance, minutesTo, pointOf } from "./course.ts";

const buoy = { north: 54, east: 8 };

it.each([
  [{ north: 55, east: 8 }, 60.04, "N"],
  [{ north: 53, east: 8 }, 60.04, "S"],
  [{ north: 54, east: 9 }, 35.29, "E"],
  [{ north: 54, east: 7 }, 35.29, "W"],
  [{ north: 54.5, east: 8.85 }, 42.35, "NE"],
])("finds %j", (place, miles, point) => {
  expect(distance(buoy, place)).toBeCloseTo(miles, 1);
  expect(pointOf(bearing(buoy, place))).toBe(point);
});

it("is nowhere away from itself, and as far there as back", () => {
  const place = { north: -33.86, east: 151.21 };
  expect(distance(buoy, buoy)).toBe(0);
  expect(distance(buoy, place)).toBeCloseTo(distance(place, buoy), 6);
});

it.each([
  [0, "N"],
  [22, "N"],
  [23, "NE"],
  [180, "S"],
  [337, "NW"],
  [338, "N"],
  [359.9, "N"],
])("calls the course %d %s", (course, point) => {
  expect(pointOf(course)).toBe(point);
});

it("says when a ship is there", () => {
  expect(minutesTo(12, 8)).toBe(90);
  expect(minutesTo(12, 0)).toBe(Number.POSITIVE_INFINITY);
});
