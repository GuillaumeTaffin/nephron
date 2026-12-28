import { Effect } from "effect";
import { expect, it } from "vite-plus/test";
import { levelOf, openGauge } from "./gauge.ts";

it.each([
  ["0392 0441", { at: 392, height: 4.41 }],
  ["0020 -0012", { at: 20, height: -0.12 }],
  ["0392", null],
  ["", null],
])("hears %j", (line, level) => {
  expect(levelOf(line)).toEqual(level);
});

it("finds high and low water", async () => {
  const program = Effect.gen(function* () {
    const gauge = yield* openGauge;
    const lines = [
      "0000 0100",
      "0100 0300",
      "0200 0440",
      "0300 0310",
      "????",
      "0400 0080",
      "0500 0190",
    ];
    yield* Effect.forEach(lines, gauge.hear);
    return yield* gauge.turns;
  });
  expect(await Effect.runPromise(program)).toEqual([
    { at: 200, height: 4.4 },
    { at: 400, height: 0.8 },
  ]);
});
