import { describe, expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { ships } from "./examples.ts";
import { assigned, type Job, needsPilot, type Pilot } from "./pilot.ts";

const day = { from: at("Mon 06:00"), to: at("Mon 18:00") };
const pilots: readonly Pilot[] = [
  { name: "Berit", upTo: 400, on: day },
  { name: "Olu", upTo: 200, on: day },
];
const job = (ship: Job["ship"], from: string, to: string): Job => ({
  ship,
  from: at(from),
  to: at(to),
});

it.each([
  ["alma", true],
  ["northern-star", true],
  ["kestrel", true],
  ["selma", false],
] as const)("says whether %s needs a pilot: %s", (id, needs) => {
  expect(needsPilot(ships[id])).toBe(needs);
});

describe("the pilots of a day", () => {
  it("take the ships that their licence allows, the smallest licence first", () => {
    const jobs = [
      job(ships.alma, "Mon 08:00", "Mon 10:00"),
      job(ships["northern-star"], "Mon 09:00", "Mon 11:30"),
    ];
    expect([...assigned(jobs, pilots)]).toEqual([
      ["alma", "Olu"],
      ["northern-star", "Berit"],
    ]);
  });
  it("take one ship at a time", () => {
    const jobs = [
      job(ships.alma, "Mon 08:00", "Mon 10:00"),
      job(ships.kestrel, "Mon 09:00", "Mon 10:30"),
      job(ships["northern-star"], "Mon 10:00", "Mon 12:00"),
    ];
    expect([...assigned(jobs, pilots).values()]).toEqual(["Olu", "Berit", null]);
  });
  it("take none outside their hours, and none that needs no pilot", () => {
    const jobs = [
      job(ships.alma, "Mon 17:00", "Mon 19:00"),
      job(ships.selma, "Mon 08:00", "Mon 09:00"),
    ];
    expect([...assigned(jobs, pilots)]).toEqual([["alma", null]]);
  });
});
