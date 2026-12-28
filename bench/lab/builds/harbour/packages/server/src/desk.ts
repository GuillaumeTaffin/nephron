import { fakeCrane, secondsBetween, slotOf } from "@harbour/crane";
import { openGauge } from "@harbour/gauge";
import { openBoard, readOut } from "@harbour/notices";
import { countriesOf, GateBook, gateSays } from "@harbour/pass";
import { openWatch } from "@harbour/radio";
import { onDuty, turnusOf } from "@harbour/roster";
import { Effect } from "effect";

/** One round of the port, as the person at the desk makes it each morning. */
export const morning = Effect.fnUntraced(function* (gates: string, journal: string) {
  const board = yield* openBoard;
  const notice = yield* board.post("# The port is open", 1440);
  const watch = yield* openWatch({ north: 54, east: 8 });
  const reach = { rows: 4, columns: 20, levels: 5 };
  const crane = fakeCrane({ reach, journal, brakes: true });
  const [first, last] = [slotOf("A00.0"), slotOf("D19.0")];
  if (first !== null) yield* crane.put("test", first);
  const gauge = yield* openGauge;
  yield* gauge.hear("0000 0100");
  const people = ["Ines", "Berit", "Olu", "Jan"];
  const duty = onDuty(people, 360) ?? "";
  const [plate, tickets] = ["HH-AB 123", ["HH-AB 123", "EL 12345"]];
  const book = new GateBook(gates);
  return {
    duty,
    shifts: turnusOf(people, duty).shifts.length,
    turns: (yield* gauge.turns).length,
    notice: readOut(notice),
    near: (yield* watch.within(12)).length,
    crane: first === null || last === null ? 0 : secondsBetween(first, last),
    gate: gateSays(plate, tickets, { from: 6, to: 20 }, 7),
    inside: book.inside.length,
    from: countriesOf(plate),
  };
});
