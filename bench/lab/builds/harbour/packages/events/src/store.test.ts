import { appendFileSync, chmodSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { NodeFileSystem } from "@effect/platform-node";
import type { Happening } from "@harbour/port";
import { folder } from "@harbour/testing";
import { Effect, type FileSystem } from "effect";
import { afterEach, beforeEach, expect, it } from "vite-plus/test";
import { openStore } from "./store.ts";

const sailed = (at: number, to: string): Happening => ({
  at,
  source: { by: "radar" },
  _tag: "Sailed",
  call: "c1",
  to,
});
const run = <A, E>(effect: Effect.Effect<A, E, FileSystem.FileSystem>): Promise<A> =>
  Effect.runPromise(effect.pipe(Effect.provide(NodeFileSystem.layer)));

let place = folder("events");
let file = "";
beforeEach(() => {
  place = folder("events");
  file = join(place.path, "events.jsonl");
});
afterEach(() => place.remove());

it("begins without a file", async () => {
  const store = await run(openStore(file));
  expect(store.count()).toBe(0);
});

it("numbers its events from one", async () => {
  const store = await run(openStore(file));
  expect(await run(store.add(sailed(1, "Oslo")))).toBe(1);
  expect(await run(store.add(sailed(2, "Riga")))).toBe(2);
  expect(store.after(1)).toEqual([{ number: 2, event: sailed(2, "Riga") }]);
});

it("knows its events when it is opened again", async () => {
  const store = await run(openStore(file));
  await run(store.add(sailed(1, "Oslo")));
  const again = await run(openStore(file));
  expect(again.after(0)).toEqual(store.after(0));
});

it("leaves out a line that was cut off", async () => {
  const store = await run(openStore(file));
  await run(store.add(sailed(1, "Oslo")));
  appendFileSync(file, '{"at":2,"sou');
  expect((await run(openStore(file))).count()).toBe(1);
});

it.skipIf(process.platform !== "win32")("opens a file that Windows holds", async () => {
  writeFileSync(file, "");
  chmodSync(file, 0o444);
  expect((await run(openStore(file))).count()).toBe(0);
});
