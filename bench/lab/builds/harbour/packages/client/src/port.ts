import { after, emptyPort, type Port, type Happening } from "@harbour/port";

/** What the page knows: the port, and whether what it shows is still true. */
export type State = {
  readonly port: Port;
  readonly line: "live" | "lost";
  /** The number of the last event, to ask the server for those behind it. */
  readonly seen: number;
};

export type Message =
  | { readonly _tag: "Event"; readonly number: number; readonly event: Happening }
  | { readonly _tag: "Lost" }
  | { readonly _tag: "Back" };

export const start: State = { port: emptyPort, line: "live", seen: 0 };

export const next = (state: State, message: Message): State => {
  switch (message._tag) {
    case "Event":
      // The server sends the last events again after a break.
      if (message.number <= state.seen) return state;
      return { ...state, port: after(state.port, message.event), seen: message.number };
    case "Lost":
      return { ...state, line: "lost" };
    case "Back":
      return { ...state, line: "live" };
  }
};
