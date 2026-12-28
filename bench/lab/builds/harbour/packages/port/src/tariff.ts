import { lasting } from "./clock.ts";
import type { Kind, Ship } from "./ship.ts";

/** Cents for each metre of the ship and each day begun. */
const perMetre: Readonly<Record<Kind, number>> = {
  container: 420,
  tanker: 510,
  bulk: 380,
  ferry: 240,
  cruise: 460,
  tug: 90,
};

export type Due = { readonly what: string; readonly cents: number };

const daysOf = (minutes: number): number => Math.max(1, Math.ceil(minutes / 1440));

/** Ships that come often pay less: from the fifth call of a year, and again from the twentieth. */
export const discountOf = (calls: number): number => (calls >= 20 ? 0.15 : calls >= 5 ? 0.05 : 0);

export const duesOf = (ship: Ship, minutes: number, calls = 1): readonly Due[] => {
  const berth = ship.length * perMetre[ship.kind] * daysOf(minutes);
  const discount = Math.round(berth * discountOf(calls));
  return [
    { what: `Berth, ${ship.length} m, ${lasting(minutes)}`, cents: berth },
    ...(discount > 0 ? [{ what: `Discount, call ${calls}`, cents: -discount }] : []),
    ...(ship.kind === "tanker" ? [{ what: "Fire watch", cents: 85_000 * daysOf(minutes) }] : []),
  ];
};
