import { describe, expect, it } from "vite-plus/test";
import { type Item, manifestOf, mayTouch } from "./manifest.ts";

const item = (hazard: string | null): Item => ({
  container: "CSQU3054383",
  goods: "goods",
  tonnes: 1,
  hazard,
});

describe("a manifest", () => {
  it("has one container for each line", () => {
    const { items, wrong } = manifestOf(
      "CSQU3054383; paint; 12.5 t; class 3\n\ncsqu 305438 3; bicycles; 8 t\n",
    );
    expect(wrong).toEqual([]);
    expect(items).toEqual([
      { container: "CSQU3054383", goods: "paint", tonnes: 12.5, hazard: "3" },
      { container: "CSQU3054383", goods: "bicycles", tonnes: 8, hazard: null },
    ]);
  });
  it("names each line that it cannot read", () => {
    const { items, wrong } = manifestOf("CSQU3054384; paint; 1 t\nCSQU3054383; ; 1 t\n");
    expect(items).toEqual([]);
    expect(wrong).toEqual([
      'Line 1: no container number: "CSQU3054384"',
      "Line 2: no goods or no weight",
    ]);
  });
  it("may be empty", () => {
    expect(manifestOf("")).toEqual({ items: [], wrong: [] });
  });
});

it.each([
  ["3", "5.1", false],
  ["5.1", "3", false],
  ["1", "3", false],
  ["3", "3", true],
  ["8", "3", true],
  ["4.3", "8", false],
  [null, "1", true],
  [null, null, true],
])("lets class %s touch class %s: %s", (one, other, may) => {
  expect(mayTouch(item(one), item(other))).toBe(may);
});
