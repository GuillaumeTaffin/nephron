import { shown } from "./clock.ts";
import type { Stay } from "./plan.ts";
import type { Due } from "./tariff.ts";

export type Invoice = {
  readonly number: string;
  readonly to: string;
  readonly dues: readonly Due[];
  readonly net: number;
  readonly tax: number;
  readonly total: number;
};

/** "1,234.50", with a sign before a sum given back. */
export const euros = (cents: number): string => {
  const [whole, rest] = (Math.abs(cents) / 100).toFixed(2).split(".");
  const grouped = (whole ?? "0").replaceAll(/\B(?=(\d{3})+$)/gu, ",");
  return `${cents < 0 ? "-" : ""}${grouped}.${rest ?? "00"}`;
};

export const invoiceOf = (
  number: string,
  to: string,
  dues: readonly Due[],
  rate = 0.21,
): Invoice => {
  const net = dues.reduce((sum, due) => sum + due.cents, 0);
  const tax = Math.round(net * rate);
  return { number, to, dues, net, tax, total: net + tax };
};

export const invoiceText = (invoice: Invoice, stay: Stay): string =>
  [
    `Invoice ${invoice.number} for ${invoice.to}`,
    `${stay.ship} at ${stay.berth}, ${shown(stay.from)} to ${shown(stay.to)}`,
    ...invoice.dues.map((due) => `${due.what}: ${euros(due.cents)}`),
    `Net ${euros(invoice.net)}, tax ${euros(invoice.tax)}`,
    `Total ${euros(invoice.total)}`,
  ].join("\n");
