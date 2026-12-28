import type { Call } from "@harbour/port";
import { Ship } from "lucide-react";
import type { ReactNode } from "react";

/** All that is known of one visit of a ship. */
export const CallPanel = ({ call }: { readonly call: Call }): ReactNode => (
  <section aria-label={call.name}>
    <h2>
      <Ship aria-hidden /> {call.name}
    </h2>
    <p>{call.berth === null ? "Not at a berth" : `At ${call.berth}`}</p>
    <h3>Orders</h3>
    <ul aria-label="Orders">
      {call.orders.map((order) => (
        <li key={order.id}>
          {order.service}, {order.note}: {order.answer ?? "open"}
        </li>
      ))}
    </ul>
    <h3>Notes</h3>
    <ul aria-label="Notes">
      {call.notes.map((note) => (
        <li key={`${note.by} ${note.text}`}>
          {note.by}: {note.text}
        </li>
      ))}
    </ul>
  </section>
);
