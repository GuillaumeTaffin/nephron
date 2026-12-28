import { shown, type Span } from "./clock.ts";

/** Three shifts a day: early from 06:00, late from 14:00, night from 22:00. */
export type Shift = Span & { readonly name: "early" | "late" | "night" };

const eight = 8 * 60;
const names = ["early", "late", "night"] as const;

export const shiftAt = (moment: number): Shift => {
  const index = Math.floor((moment - 360) / eight);
  const from = index * eight + 360;
  return { name: names[((index % 3) + 3) % 3] ?? "early", from, to: from + eight };
};

/** The parts of a job, one for each shift that works on it. */
export const partsOf = (job: Span): readonly Shift[] => {
  const parts: Shift[] = [];
  for (let from = job.from; from < job.to;) {
    const shift = shiftAt(from);
    const to = Math.min(shift.to, job.to);
    parts.push({ name: shift.name, from, to });
    from = to;
  }
  return parts;
};

export const shiftLine = (shift: Shift): string =>
  `${shift.name}, ${shown(shift.from)} to ${shown(shift.to)}`;
