import { expect, it } from "vite-plus/test";
import { waitAfter } from "./retry.ts";

it.each([
  [0, 500],
  [1, 1000],
  [5, 16_000],
  [6, 30_000],
  [2000, 30_000],
])("waits after %d tries for %d ms", (tries, wait) => {
  expect(waitAfter(tries)).toBe(wait);
});
