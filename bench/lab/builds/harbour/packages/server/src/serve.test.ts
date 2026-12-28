import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { folder } from "@harbour/testing";
import { afterAll, beforeAll, expect, it } from "vite-plus/test";
import { serve, type Served } from "./serve.ts";

const place = folder("server");
let served: Served;
beforeAll(async () => {
  writeFileSync(join(place.path, "index.html"), "<h1>Harbour</h1>");
  served = await serve({ page: place.path, events: join(place.path, "events.jsonl"), port: 0 });
});
afterAll(async () => {
  await served.close();
  place.remove();
});

it("gives the page", async () => {
  const response = await fetch(served.address);
  expect(response.headers.get("content-type")).toContain("text/html");
  expect(await response.text()).toBe("<h1>Harbour</h1>");
});

it.each(["/nothing.js", "/../secret", "/%2e%2e/secret"])("has nothing at %s", async (path) => {
  expect((await fetch(`${served.address}${path}`)).status).toBe(404);
});

it("takes an event, and numbers it", async () => {
  const event = { at: 1, source: { by: "radar" }, _tag: "Sailed", call: "c1", to: "Oslo" };
  const response = await fetch(`${served.address}/events`, {
    method: "POST",
    body: JSON.stringify(event),
  });
  expect([response.status, await response.text()]).toEqual([201, "1\n"]);
});

it("refuses what is no event", async () => {
  const response = await fetch(`${served.address}/events`, { method: "POST", body: "{}" });
  expect(response.status).toBe(400);
});
