import { isSamePlate } from "./plate.ts";

/** Hours in which a gate is open, from 0 to 24. A gate may be open over midnight. */
export type Hours = { readonly from: number; readonly to: number };

export type Answer = "open" | "closed now" | "not on the list";

export const isOpen = ({ from, to }: Hours, hour: number): boolean =>
  from <= to ? hour >= from && hour < to : hour >= from || hour < to;

export const gateSays = (
  plate: string,
  plates: readonly string[],
  hours: Hours,
  hour: number,
): Answer => {
  if (!plates.some((known) => isSamePlate(known, plate))) return "not on the list";
  return isOpen(hours, hour) ? "open" : "closed now";
};
