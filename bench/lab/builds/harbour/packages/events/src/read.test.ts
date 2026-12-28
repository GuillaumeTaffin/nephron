import { expect, it } from "vite-plus/test";
import { eventOf } from "./read.ts";

const source = { by: "radar" };

it.each([
  { at: 1, source, _tag: "Announced", call: "c", ship: "s", name: "S", kind: "tug", from: "Kiel" },
  { at: 1, source, _tag: "Moored", call: "c", berth: "K1" },
  { at: 1, source, _tag: "Shifted", call: "c", from: "K1", to: "K2" },
  { at: 1, source, _tag: "Ordered", call: "c", order: "o", service: "tug", note: "" },
  { at: 1, source, _tag: "Done", order: "o", report: "" },
  { at: 1, source, _tag: "Refused", order: "o", why: "" },
  { at: 1, source, _tag: "Noted", call: "c", text: "" },
  { at: 1, source, _tag: "Sailed", call: "c", to: "Oslo" },
])("reads $_tag", (event) => {
  expect(eventOf(JSON.stringify(event))).toEqual(event);
});

it.each([
  "",
  "{",
  "[]",
  "null",
  "{}",
  '{"at":"1","source":{"by":"radar"},"_tag":"Sailed","call":"c","to":"Oslo"}',
  '{"at":1,"source":"radar","_tag":"Sailed","call":"c","to":"Oslo"}',
  '{"at":1,"source":{"by":"radar"},"_tag":"Sailed","call":"c"}',
  '{"at":1,"source":{"by":"radar"},"_tag":"Sunk","call":"c"}',
])("reads no event from %j", (line) => {
  expect(eventOf(line)).toBeNull();
});
