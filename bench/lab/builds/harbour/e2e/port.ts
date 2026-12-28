import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { type Served, serve } from "@harbour/server";
import { test as base } from "@playwright/test";

/** A port of its own for each test. What its server says is shown, beats and all. */
export const test = base.extend<{ port: Served }>({
  port: async ({}, use) => {
    const folder = mkdtempSync(join(tmpdir(), "harbour-e2e-"));
    const served = await serve({
      page: resolve("packages/desk/dist"),
      events: join(folder, "events.jsonl"),
      port: 0,
      beat: 300,
      say: (text) => console.log(text),
    });
    await use(served);
    await served.close();
    rmSync(folder, { recursive: true });
  },
});
