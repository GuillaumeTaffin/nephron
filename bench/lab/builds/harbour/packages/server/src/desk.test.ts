import { join } from "node:path";
import { folder } from "@harbour/testing";
import { Effect } from "effect";
import { expect, it } from "vite-plus/test";
import { morning } from "./desk.ts";

it("makes its round", async () => {
  const place = folder("desk");
  const round = await Effect.runPromise(
    morning(join(place.path, "gates"), join(place.path, "crane.log")),
  );
  place.remove();
  expect(round).toEqual({
    duty: "Ines",
    shifts: 5,
    turns: 0,
    notice: "Notice 1: The port is open",
    near: 0,
    crane: 76,
    gate: "open",
    inside: 0,
    from: ["D"],
  });
});
