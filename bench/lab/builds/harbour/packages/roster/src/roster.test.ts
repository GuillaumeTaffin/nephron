import { at } from "@harbour/port";
import { expect, it } from "vite-plus/test";
import { onDuty, turnusOf } from "./roster.ts";

const people = ["Ines", "Berit", "Olu", "Jan"];

it.each([
  ["Mon 05:00", "Ines"],
  ["Mon 06:00", "Ines"],
  ["Mon 14:00", "Berit"],
  ["Tue 02:00", "Olu"],
  ["Tue 07:00", "Jan"],
  ["Tue 15:00", "Ines"],
])("knows who is on duty at %s: %s", (moment, name) => {
  expect(onDuty(people, at(moment))).toBe(name);
});

it("has nobody when there is nobody", () => {
  expect(onDuty([], 0)).toBeNull();
});

it("gives each a week", () => {
  expect(turnusOf(people, "Jan").shifts).toEqual([
    "early 2",
    "late 3",
    "night 4",
    "early 6",
    "late 7",
  ]);
});
