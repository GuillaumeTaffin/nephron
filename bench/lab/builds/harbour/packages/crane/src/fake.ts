import { appendFileSync } from "node:fs";
import { Effect } from "effect";
import { type Crane, CraneError, type Options, type Slot } from "./crane.ts";
import { isSameSlot, isWithin, slotText } from "./yard.ts";

/** A crane without steel: for tests, and for the page when the port is asleep. */
export const fakeCrane = ({ reach, journal, brakes }: Options): Crane => {
  const yard = new Map<string, Slot>();
  let stopped = false;
  const write = (line: string): void => appendFileSync(journal, `${line}\n`);
  const isTaken = (slot: Slot): boolean => [...yard.values()].some((it) => isSameSlot(it, slot));
  const refusal = (slot: Slot): CraneError["reason"] | null => {
    if (stopped && brakes) return "stopped";
    if (!isWithin(reach, slot)) return "out of reach";
    if (isTaken(slot)) return "slot taken";
    return slot.level > 0 && !isTaken({ ...slot, level: slot.level - 1 }) ? "nothing below" : null;
  };
  return {
    put: (box, slot) =>
      Effect.suspend(() => {
        const reason = refusal(slot);
        if (reason !== null) return Effect.fail(new CraneError({ reason }));
        yard.set(box, slot);
        write(`put ${box} ${slotText(slot)}`);
        return Effect.void;
      }),
    take: (box) =>
      Effect.suspend(() => {
        const slot = yard.get(box);
        if (stopped && brakes) return Effect.fail(new CraneError({ reason: "stopped" }));
        if (slot === undefined) return Effect.fail(new CraneError({ reason: "no such box" }));
        if (isTaken({ ...slot, level: slot.level + 1 })) {
          return Effect.fail(new CraneError({ reason: "slot taken" }));
        }
        yard.delete(box);
        write(`take ${box} ${slotText(slot)}`);
        return Effect.succeed(slot);
      }),
    find: (box) => Effect.sync(() => yard.get(box) ?? null),
    boxes: Effect.sync(() => [...yard.keys()].toSorted()),
    stop: Effect.sync(() => {
      stopped = true;
      write("stop");
    }),
    start: Effect.sync(() => {
      stopped = false;
      write("start");
    }),
  };
};
