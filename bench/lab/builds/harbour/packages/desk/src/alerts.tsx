import { addressOf } from "@harbour/client";
import { openOrders, type Port } from "@harbour/port";
import { Bell } from "lucide-react";
import type { ReactNode } from "react";

/** The orders that wait for an answer, each with the way to its ship. */
export const Alerts = ({ port }: { readonly port: Port }): ReactNode => {
  const open = openOrders(port);
  if (open.length === 0) return null;
  return (
    <section aria-label="Alerts">
      <h2>
        <Bell aria-hidden /> {open.length} open
      </h2>
      <ul>
        {open.map(({ ship, order }) => (
          <li key={order.id}>
            <a
              href={addressOf({
                _tag: "Call",
                id: port.calls.find((call) => call.name === ship)?.id ?? "",
              })}
            >
              {ship} asks for a {order.service}: {order.note}
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
};
