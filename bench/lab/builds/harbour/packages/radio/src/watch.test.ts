import { Effect } from "effect";
import { expect, it } from "vite-plus/test";
import { openWatch } from "./watch.ts";

it("knows the ships that are near", async () => {
  const seattle = { north: 47.6, east: -122.34 };
  const program = Effect.gen(function* () {
    const watch = yield* openWatch(seattle);
    const isHeard = yield* watch.hear("!AIVDM,1,1,,B,177KQJ5000G?tO`K>RA1wUbN0TKH,0*5C");
    const isNoise = yield* watch.hear("noise");
    return { isHeard, isNoise, near: yield* watch.within(5), here: yield* watch.within(0.1) };
  });
  const { isHeard, isNoise, near, here } = await Effect.runPromise(program);
  expect([isHeard, isNoise]).toEqual([true, false]);
  expect(near.map((one) => one.report.mmsi)).toEqual(["477553000"]);
  expect(here).toEqual([]);
});
