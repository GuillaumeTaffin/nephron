import { existsSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { NodeFileSystem } from "@effect/platform-node";
import { folder } from "@harbour/testing";
import { Effect } from "effect";
import { afterAll, expect, it } from "vite-plus/test";
import { backUp, kept } from "./copies.ts";

const place = folder("backup");
afterAll(() => place.remove());

const march = Array.from({ length: 31 }, (_, day) => `2026-03-${String(day + 1).padStart(2, "0")}`);

it("keeps the last days, and the last of each month before", () => {
  expect(kept(["2026-01-30", "2026-01-31", "2026-02-27", ...march], 3)).toEqual([
    "2026-03-31",
    "2026-03-30",
    "2026-03-29",
    "2026-02-27",
    "2026-01-31",
  ]);
});

it("keeps all while there are few", () => {
  expect(kept(march.slice(0, 5))).toHaveLength(5);
  expect(kept([])).toEqual([]);
});

it("copies the file, and takes old copies away", async () => {
  const [file, copies] = [join(place.path, "events.jsonl"), join(place.path, "copies")];
  writeFileSync(file, "{}\n");
  for (const day of march) {
    // One after the other, as the days come.
    await Effect.runPromise(backUp(file, copies, day).pipe(Effect.provide(NodeFileSystem.layer)));
  }
  expect(readdirSync(copies)).toHaveLength(7);
  expect(existsSync(join(copies, "events-2026-03-31.jsonl"))).toBe(true);
});
