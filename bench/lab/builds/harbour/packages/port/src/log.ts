import { shown } from "./clock.ts";
import type { Port, Happening } from "./events.ts";

/** A line of the watch book, for a person to read. */
export type Line = {
  readonly at: string;
  readonly by: string;
  readonly text: string;
  readonly call: string | null;
};

const sourceText = ({ by, desk }: Happening["source"]): string =>
  desk === undefined ? by : `${by} (${desk})`;

const nameOf = (port: Port, id: string): string =>
  port.calls.find((call) => call.id === id)?.name ?? `call ${id}`;

const orderOf = (port: Port, id: string): { readonly call: string; readonly text: string } => {
  for (const call of port.calls) {
    const order = call.orders.find((one) => one.id === id);
    if (order !== undefined) return { call: call.id, text: `the ${order.service} of ${call.name}` };
  }
  return { call: "", text: `order ${id}` };
};

const textOf = (port: Port, event: Happening): string => {
  switch (event._tag) {
    case "Announced":
      return `${event.name} is on its way from ${event.from}`;
    case "Moored":
      return `${nameOf(port, event.call)} lies at ${event.berth}`;
    case "Shifted": {
      const why = event.why === undefined ? "" : `: ${event.why}`;
      return `${nameOf(port, event.call)} moved from ${event.from} to ${event.to}${why}`;
    }
    case "Ordered":
      return `${nameOf(port, event.call)} asks for a ${event.service}: ${event.note}`;
    case "Done":
      return `Done, ${orderOf(port, event.order).text}: ${event.report}`;
    case "Refused":
      return `Refused, ${orderOf(port, event.order).text}: ${event.why}`;
    case "Noted":
      return `${nameOf(port, event.call)}: ${event.text}`;
    case "Sailed":
      return `${nameOf(port, event.call)} sailed for ${event.to}`;
  }
};

const callOf = (port: Port, event: Happening): string | null =>
  "call" in event ? event.call : orderOf(port, event.order).call || null;

export const lineOf = (port: Port, event: Happening): Line => ({
  at: shown(event.at),
  by: sourceText(event.source),
  text: textOf(port, event),
  call: callOf(port, event),
});

/** What a person has not seen: all after the moment they left, but not what they did themselves. */
export const since = (
  events: readonly Happening[],
  moment: number,
  person: string,
): readonly Happening[] =>
  events.filter((event) => event.at > moment && event.source.by !== person);
