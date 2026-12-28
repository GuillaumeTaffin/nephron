import type { Happening } from "@harbour/port";
import { expect, it } from "vite-plus/test";
import { type Message, next, start } from "./port.ts";

const announced: Happening = {
  at: 10,
  source: { by: "radar" },
  _tag: "Announced",
  call: "c1",
  ship: "alma",
  name: "Alma",
  kind: "tanker",
  from: "Bergen",
};
const moored: Happening = {
  at: 20,
  source: { by: "radar" },
  _tag: "Moored",
  call: "c1",
  berth: "O1",
};
const messages: readonly Message[] = [
  { _tag: "Event", number: 1, event: announced },
  { _tag: "Event", number: 2, event: moored },
];

it("follows the port", () => {
  const state = messages.reduce(next, start);
  expect(state.port.calls[0]?.berth).toBe("O1");
  expect(state.seen).toBe(2);
});

it("takes an event once, however often it is sent", () => {
  const once = messages.reduce(next, start);
  expect([...messages, ...messages].reduce(next, start)).toEqual(once);
});

it("keeps the port while the line is lost, and says so", () => {
  const lost = next(messages.reduce(next, start), { _tag: "Lost" });
  expect(lost.line).toBe("lost");
  expect(lost.port.calls).toHaveLength(1);
  expect(next(lost, { _tag: "Back" }).line).toBe("live");
});
