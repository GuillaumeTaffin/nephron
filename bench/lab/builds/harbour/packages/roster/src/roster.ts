import { at, partsOf } from "@harbour/port";

export type Turnus = { readonly name: string; readonly shifts: readonly string[] };

/** Who is on duty: the people take the shifts in turn, one after the other, from Monday on. */
export const onDuty = (people: readonly string[], moment: number): string | null => {
  if (people.length === 0) return null;
  const count = partsOf({
    from: at("Mon 06:00"),
    to: Math.max(moment, at("Mon 06:00")) + 1,
  }).length;
  return people[(count - 1) % people.length] ?? null;
};

/** The shifts of one person in a week, as they stand on the board. */
export const turnusOf = (people: readonly string[], name: string): Turnus => {
  const week = partsOf({ from: at("Mon 06:00"), to: at("Sun 22:00") });
  const shifts = week.filter((_, index) => people[index % people.length] === name);
  return {
    name,
    shifts: shifts.map((shift) => `${shift.name} ${Math.floor(shift.from / 1440) + 1}`),
  };
};
