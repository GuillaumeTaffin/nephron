import { describe, expect, it } from "vite-plus/test";
import { isSameSlot, isWithin, secondsBetween, slotOf, slotText } from "./yard.ts";

const reach = { rows: 4, columns: 20, levels: 5 };

describe("a slot of the yard", () => {
  it.each([
    ["A00.0", { row: 0, column: 0, level: 0 }],
    ["B07.2", { row: 1, column: 7, level: 2 }],
    ["Z99.9", { row: 25, column: 99, level: 9 }],
  ])("%s is read and written", (text, slot) => {
    expect(slotOf(text)).toEqual(slot);
    expect(slotText(slot)).toBe(text);
  });
  it.each(["", "B7.2", "b07.2", "B07", "B07.12"])("%j is none", (text) => {
    expect(slotOf(text)).toBeNull();
  });
  it.each([
    ["A00.0", true],
    ["D19.4", true],
    ["E00.0", false],
    ["A20.0", false],
    ["A00.5", false],
  ])("%s is within reach: %s", (text, within) => {
    const slot = slotOf(text);
    expect(slot !== null && isWithin(reach, slot)).toBe(within);
  });
  it("is the same only at the same level", () => {
    const slot = { row: 1, column: 7, level: 2 };
    expect(isSameSlot(slot, { ...slot })).toBe(true);
    expect(isSameSlot(slot, { ...slot, level: 1 })).toBe(false);
  });
});

it.each([
  ["A00.0", "A00.0", 0],
  ["A00.0", "A10.0", 40],
  ["A00.0", "D10.0", 40],
  ["A00.0", "D00.2", 33],
])("from %s to %s it takes %d s", (one, other, seconds) => {
  const [from, to] = [slotOf(one), slotOf(other)];
  if (from !== null && to !== null) expect(secondsBetween(from, to)).toBe(seconds);
});
