import { expect, it } from "vite-plus/test";
import { addressOf, viewAt } from "./link.ts";

it.each(["#/", "#/tide", "#/calls/c1", "#/calls/c-20"])(
  "opens %s, and writes it the same",
  (hash) => {
    expect(addressOf(viewAt(hash))).toBe(hash);
  },
);

it.each(["", "#", "#/calls/", "#/calls/c1/x", "#/tides"])("shows the berths for %j", (hash) => {
  expect(viewAt(hash)).toEqual({ _tag: "Berths" });
});
