import { expect, it } from "vite-plus/test";
import { idOf, shipLine, shipOf } from "./ship.ts";

it.each([
  ["Alma", "alma"],
  ["MV Northern Star", "northern-star"],
  ["mt Pequod II", "pequod-ii"],
  ["Ocean (ex Sirius)", "ocean-ex-sirius"],
  ["Ærø", "r"],
])("names the ship %j in links", (name, id) => {
  expect(idOf(name)).toBe(id);
});

it.each([
  "Alma, NO, tanker, 183 m, 11.2 m",
  "Northern Star, DK, container, 366 m, 15.5 m",
  "Little Auk, GB, tug, 28 m, 4 m",
])("reads and writes the line %j", (line) => {
  const ship = shipOf(line);
  expect(ship).not.toBeNull();
  if (ship !== null) expect(shipLine(ship)).toBe(line);
});

it.each([
  "",
  "Alma",
  "Alma, NO, submarine, 183 m, 11.2 m",
  "Alma, Norway, tanker, 183 m, 11.2 m",
  "Alma, NO, tanker, 183, 11.2 m",
  "Alma, NO, tanker, 0 m, 11.2 m",
  "Alma, NO, tanker, 183 m",
])("refuses the line %j", (line) => {
  expect(shipOf(line)).toBeNull();
});
