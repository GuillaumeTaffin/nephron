import type { Reach, Slot } from "./crane.ts";

export const isWithin = (reach: Reach, slot: Slot): boolean =>
  slot.row >= 0 &&
  slot.column >= 0 &&
  slot.level >= 0 &&
  slot.row < reach.rows &&
  slot.column < reach.columns &&
  slot.level < reach.levels;

/** "B07.2": row B, column 7, the third box from the ground. */
export const slotText = ({ row, column, level }: Slot): string =>
  `${String.fromCodePoint(65 + row)}${String(column).padStart(2, "0")}.${level}`;

export const slotOf = (text: string): Slot | null => {
  const found = /^([A-Z])(\d\d)\.(\d)$/u.exec(text);
  const [, row, column, level] = found ?? [];
  if (row === undefined) return null;
  return { row: (row.codePointAt(0) ?? 65) - 65, column: Number(column), level: Number(level) };
};

export const isSameSlot = (one: Slot, other: Slot): boolean =>
  one.row === other.row && one.column === other.column && one.level === other.level;

/** Seconds that a crane needs from one slot to another: it moves both ways at once. */
export const secondsBetween = (one: Slot, other: Slot): number =>
  Math.max(Math.abs(one.row - other.row) * 9, Math.abs(one.column - other.column) * 4) +
  (one.level + other.level) * 3;
