import { describe, expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { mergedPlan } from "./merge.ts";
import type { Stay } from "./plan.ts";
import { randomFrom } from "./random.ts";

const alma: Stay = { ship: "alma", berth: "O1", from: at("Mon 06:00"), to: at("Mon 18:00") };
const vega: Stay = { ship: "vega", berth: "K2", from: at("Mon 14:00"), to: at("Tue 02:00") };
const selma: Stay = { ship: "selma", berth: "F1", from: at("Tue 08:00"), to: at("Tue 09:00") };
const later = (stay: Stay, minutes: number): Stay => ({
  ...stay,
  from: stay.from + minutes,
  to: stay.to + minutes,
});

describe("two plans made from the same one", () => {
  const base = [alma, vega];
  it("are the same when nobody changed a thing", () => {
    expect(mergedPlan(base, base, base)).toEqual({ stays: base, both: [] });
  });
  it.each([
    ["mine", [later(alma, 60), vega], base],
    ["theirs", base, [later(alma, 60), vega]],
    ["of both, and alike", [later(alma, 60), vega], [later(alma, 60), vega]],
  ])("keep the change that is %s", (_, mine, theirs) => {
    expect(mergedPlan(base, mine, theirs)).toEqual({ stays: [later(alma, 60), vega], both: [] });
  });
  it("keep a change of one ship beside a change of another", () => {
    const merged = mergedPlan(base, [later(alma, 60), vega], [alma, later(vega, 30)]);
    expect(merged).toEqual({ stays: [later(alma, 60), later(vega, 30)], both: [] });
  });
  it("tell of a ship that both moved, and keep mine", () => {
    const merged = mergedPlan(base, [later(alma, 60), vega], [later(alma, 90), vega]);
    expect(merged).toEqual({ stays: [later(alma, 60), vega], both: ["alma"] });
  });
  it("take a ship that one added", () => {
    expect(mergedPlan(base, base, [...base, selma]).stays).toEqual([alma, vega, selma]);
    expect(mergedPlan(base, [...base, selma], base).stays).toEqual([alma, vega, selma]);
  });
  it("leave out a ship that one took away", () => {
    expect(mergedPlan(base, [alma], base)).toEqual({ stays: [alma], both: [] });
    expect(mergedPlan(base, base, [vega])).toEqual({ stays: [vega], both: [] });
  });
  it("tell when one moved the ship that the other took away", () => {
    expect(mergedPlan(base, [vega], [later(alma, 60), vega]).both).toEqual(["alma"]);
  });
  it("lose no change of one side, whatever the other leaves alone", () => {
    const random = randomFrom(11);
    for (let round = 0; round < 90_000; round += 1) {
      const plan = Array.from({ length: 12 }, (_, index): Stay => ({
        ship: `s${index}`,
        berth: `K${random(3)}`,
        from: index,
        to: index + 100,
      }));
      const changed = plan.map((stay) => (random(3) === 0 ? later(stay, 1 + random(50)) : stay));
      const merged = mergedPlan(plan, changed, plan);
      if (merged.both.length > 0) throw new Error(`Round ${round}: both`);
      if (merged.stays.some((stay, index) => stay !== changed[index])) {
        throw new Error(`Round ${round}: a change is lost`);
      }
    }
  });
});
