import { appendFileSync, mkdtempSync, readdirSync, readFileSync, rmSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vite-plus/test";
import { GateBook, type Opening } from "./book.ts";

const car = (
  minute: number,
  way: Opening["way"],
  plate = "HH-AB 123",
  gate = "north",
): Opening => ({
  minute,
  gate,
  plate,
  way,
});

describe("the gate book", () => {
  let shelf = "";
  let book = new GateBook(shelf);

  beforeEach(() => {
    // The books of a real port lie on the disk of the account, not in memory as /tmp often does.
    shelf = mkdtempSync(join(homedir(), ".cache", "gate-book-"));
    book = new GateBook(shelf, { lines: 3, full: 2 });
  });
  afterEach(() => {
    rmSync(shelf, { recursive: true });
  });
  const fill = (many: number): void => {
    for (let minute = 1; minute <= many; minute += 1)
      book.write(car(minute, "in", `B-X ${minute}`));
  };

  it("starts without a page", () => {
    expect(readdirSync(shelf)).toEqual([]);
    expect(book.pages).toBe(0);
    expect(book.openings).toEqual([]);
  });

  it("writes an opening on one line", () => {
    book.write(car(615, "in"));
    book.write(car(1102, "out", "el 12345", "west"));
    expect(readFileSync(join(shelf, "page.0"), "utf8")).toBe(
      "615 north in HHAB123\n1102 west out EL12345\n",
    );
  });

  it.each([
    [1, 1, 1],
    [3, 1, 1],
    [4, 2, 1],
    [7, 3, 1],
    [9, 3, 1],
    [10, 3, 4],
    [16, 3, 10],
  ])("after %d openings has %d pages, and goes back to opening %d", (many, pages, oldest) => {
    fill(many);
    expect(book.pages).toBe(pages);
    expect(book.openings[0]?.minute).toBe(oldest);
    expect(book.openings.at(-1)?.minute).toBe(many);
  });

  it("keeps the order of the day across its pages", () => {
    fill(8);
    expect(book.openings.map(({ minute }) => minute)).toEqual([1, 2, 3, 4, 5, 6, 7, 8]);
  });

  it("survives a line that broke off", () => {
    fill(2);
    appendFileSync(join(shelf, "page.0"), "3 nor\n");
    expect(book.openings).toHaveLength(2);
  });

  it("counts a car as inside until it leaves by any gate", () => {
    book.write(car(400, "in"));
    book.write(car(410, "in", "GZ-123-B"));
    expect(book.inside).toEqual(["HHAB123", "GZ123B"]);
    book.write(car(900, "out", "hh ab 123", "west"));
    expect(book.inside).toEqual(["GZ123B"]);
  });

  it("lets a car leave that it never saw come", () => {
    book.write(car(5, "out"));
    expect(book.inside).toEqual([]);
  });

  it("is shared by two desks", () => {
    const other = new GateBook(shelf, { lines: 3, full: 2 });
    book.write(car(400, "in"));
    other.write(car(401, "in", "EL 12345"));
    expect(book.inside).toEqual(other.inside);
    expect(book.inside).toHaveLength(2);
  });

  it.each([
    ["north", 6],
    ["west", 17],
    ["south", null],
  ])("knows the rush hour of the gate %s: %s", (gate, hour) => {
    book = new GateBook(shelf);
    for (const minute of [370, 380, 1050, 1440 + 390]) book.write(car(minute, "in"));
    book.write(car(1030, "out", "EL 12345", "west"));
    expect(book.busiest(gate)).toBe(hour);
  });
});
