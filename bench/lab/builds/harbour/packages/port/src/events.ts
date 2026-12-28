import type { Kind } from "./ship.ts";

/** Who said it: a person at a desk, or a machine of the port. */
export type Source = { readonly by: string; readonly desk?: string };

export type Announced = {
  readonly _tag: "Announced";
  readonly call: string;
  readonly ship: string;
  readonly name: string;
  readonly kind: Kind;
  readonly from: string;
};
export type Moored = { readonly _tag: "Moored"; readonly call: string; readonly berth: string };
export type Shifted = {
  readonly _tag: "Shifted";
  readonly call: string;
  readonly from: string;
  readonly to: string;
  readonly why?: string;
};
export type Ordered = {
  readonly _tag: "Ordered";
  readonly call: string;
  readonly order: string;
  readonly service: "pilot" | "tug" | "water" | "crane";
  readonly note: string;
};
export type Done = { readonly _tag: "Done"; readonly order: string; readonly report: string };
export type Refused = { readonly _tag: "Refused"; readonly order: string; readonly why: string };
export type Noted = {
  readonly _tag: "Noted";
  readonly call: string;
  readonly text: string;
  readonly about?: readonly string[];
};
export type Sailed = { readonly _tag: "Sailed"; readonly call: string; readonly to: string };

export type Happening = { readonly at: number; readonly source: Source } & (
  | Announced
  | Moored
  | Shifted
  | Ordered
  | Done
  | Refused
  | Noted
  | Sailed
);

export type Order = {
  readonly id: string;
  readonly service: Ordered["service"];
  readonly note: string;
  readonly state: "open" | "done" | "refused";
  readonly answer: string | null;
};

/** One visit of one ship. */
export type Call = {
  readonly id: string;
  readonly ship: string;
  readonly name: string;
  readonly berth: string | null;
  readonly orders: readonly Order[];
  readonly notes: readonly { readonly by: string; readonly text: string }[];
  readonly state: "announced" | "moored" | "sailed";
};

export type Port = { readonly calls: readonly Call[]; readonly at: number };

export const emptyPort: Port = { calls: [], at: 0 };

const changed = (port: Port, id: string, change: (call: Call) => Call): Port => ({
  ...port,
  calls: port.calls.map((call) => (call.id === id ? change(call) : call)),
});

const answered = (port: Port, id: string, state: Order["state"], answer: string): Port => ({
  ...port,
  calls: port.calls.map((call) => ({
    ...call,
    orders: call.orders.map((order) => (order.id === id ? { ...order, state, answer } : order)),
  })),
});

/** What an event makes of the port. An event about a call that nobody announced changes nothing. */
export const after = (before: Port, event: Happening): Port => {
  const port = { ...before, at: Math.max(before.at, event.at) };
  switch (event._tag) {
    case "Announced": {
      if (port.calls.some((call) => call.id === event.call)) return port;
      const call: Call = {
        id: event.call,
        ship: event.ship,
        name: event.name,
        berth: null,
        orders: [],
        notes: [],
        state: "announced",
      };
      return { ...port, calls: [...port.calls, call] };
    }
    case "Moored":
      return changed(port, event.call, (call) => ({
        ...call,
        berth: event.berth,
        state: "moored",
      }));
    case "Shifted":
      return changed(port, event.call, (call) =>
        call.berth === event.from ? { ...call, berth: event.to } : call,
      );
    case "Ordered": {
      const { order: id, service, note } = event;
      const order: Order = { id, service, note, state: "open", answer: null };
      return changed(port, event.call, (call) => ({ ...call, orders: [...call.orders, order] }));
    }
    case "Done":
      return answered(port, event.order, "done", event.report);
    case "Refused":
      return answered(port, event.order, "refused", event.why);
    case "Noted": {
      const note = { by: event.source.by, text: event.text };
      return changed(port, event.call, (call) => ({ ...call, notes: [...call.notes, note] }));
    }
    case "Sailed":
      return changed(port, event.call, (call) => ({ ...call, berth: null, state: "sailed" }));
  }
};

export const portOf = (events: readonly Happening[]): Port => events.reduce(after, emptyPort);

/** The orders that nobody has answered, with the name of the ship. */
export const openOrders = (
  port: Port,
): readonly { readonly ship: string; readonly order: Order }[] =>
  port.calls.flatMap((call) =>
    call.orders
      .filter((order) => order.state === "open")
      .map((order) => ({ ship: call.name, order })),
  );

/** The ship at a berth, if there is one. */
export const atBerth = (port: Port, berth: string): Call | null =>
  port.calls.find((call) => call.berth === berth) ?? null;
