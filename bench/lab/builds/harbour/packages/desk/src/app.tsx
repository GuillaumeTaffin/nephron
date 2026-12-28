import { addressOf, usePort, type View, viewAt } from "@harbour/client";
import { Anchor, ChartSpline } from "lucide-react";
import { type ReactNode, useEffect, useState } from "react";
import { Alerts } from "./alerts.tsx";
import { Berths } from "./berths.tsx";
import { Tide } from "./tide.tsx";

/** The page that is open, also after the browser goes back or forward. */
const useView = (): View => {
  const [hash, setHash] = useState(location.hash);
  useEffect(() => {
    const turn = new AbortController();
    addEventListener("hashchange", () => setHash(location.hash), { signal: turn.signal });
    return () => turn.abort();
  }, []);
  return viewAt(hash);
};

export const App = (): ReactNode => {
  const view = useView();
  const { port, line } = usePort("/events");
  return (
    <>
      <header>
        <h1>Harbour</h1>
        <nav aria-label="Pages">
          <a href={addressOf({ _tag: "Berths" })}>
            <Anchor aria-hidden /> Berths
          </a>
          <a href={addressOf({ _tag: "Tide" })}>
            <ChartSpline aria-hidden /> Tide
          </a>
        </nav>
        {line === "lost" && <p role="status">No answer from the port. What you see may be old.</p>}
      </header>
      <main>
        <Alerts port={port} />
        {view._tag === "Tide" ? (
          <Tide />
        ) : (
          <Berths port={port} chosen={view._tag === "Call" ? view.id : null} />
        )}
      </main>
    </>
  );
};
