import type { Happening } from "@harbour/port";
import { useEffect, useReducer } from "react";
import { next, start, type State } from "./port.ts";
import { waitAfter } from "./retry.ts";

/** The port as the server tells it, for as long as the page is open. */
export const usePort = (address: string): State => {
  const [state, tell] = useReducer(next, start);
  useEffect(() => {
    let tries = 0;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let source: EventSource | undefined;
    const open = (): void => {
      source = new EventSource(address);
      source.addEventListener("open", () => {
        tries = 0;
        tell({ _tag: "Back" });
      });
      source.addEventListener("message", (message: MessageEvent<string>) => {
        // The server and this page come from one checkout, so the shape is known.
        const event = JSON.parse(message.data) as Happening;
        tell({ _tag: "Event", number: Number(message.lastEventId), event });
      });
      source.addEventListener("error", () => {
        tell({ _tag: "Lost" });
        source?.close();
        timer = setTimeout(open, waitAfter(tries));
        tries += 1;
      });
    };
    open();
    return () => {
      clearTimeout(timer);
      source?.close();
    };
  }, [address]);
  return state;
};
