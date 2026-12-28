import { addressOf } from "@harbour/client";
import { atBerth, berths, type Port } from "@harbour/port";
import type { ReactNode } from "react";
import { CallPanel } from "./call.tsx";

type Props = { readonly port: Port; readonly chosen: string | null };

export const Berths = ({ port, chosen }: Props): ReactNode => {
  const call = port.calls.find((one) => one.id === chosen);
  return (
    <div className="berths">
      <ul aria-label="Berths">
        {Object.values(berths).map((berth) => {
          const ship = atBerth(port, berth.id);
          return (
            <li key={berth.id} aria-label={berth.id}>
              <strong>{berth.id}</strong> <span>{berth.quay}</span>{" "}
              {ship === null ? (
                "free"
              ) : (
                <a href={addressOf({ _tag: "Call", id: ship.id })}>{ship.name}</a>
              )}
            </li>
          );
        })}
      </ul>
      {call !== undefined && <CallPanel call={call} />}
    </div>
  );
};
