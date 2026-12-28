import { type Position, distance, minutesTo } from "@harbour/port";
import { Effect, Ref } from "effect";
import { reportOf, type Report } from "./ais.ts";

export type Heard = { readonly report: Report; readonly miles: number; readonly minutes: number };

/** Listens to the reports of all ships, and knows which of them come near. */
export const openWatch = Effect.fnUntraced(function* (harbour: Position) {
  const heard = yield* Ref.make<ReadonlyMap<string, Heard>>(new Map());
  return {
    hear: (sentence: string) => {
      const report = reportOf(sentence);
      if (report === null) return Effect.succeed(false);
      const miles = distance(report, harbour);
      const one: Heard = { report, miles, minutes: minutesTo(miles, report.knots) };
      return Ref.update(heard, (all) => new Map([...all, [report.mmsi, one]])).pipe(
        Effect.as(true),
      );
    },
    within: (miles: number) =>
      Ref.get(heard).pipe(
        Effect.map((all) => [...all.values()].filter((one) => one.miles <= miles)),
      ),
  };
});
