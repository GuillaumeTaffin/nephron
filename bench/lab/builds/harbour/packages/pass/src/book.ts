import {
  appendFileSync,
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  renameSync,
  rmSync,
} from "node:fs";
import { join } from "node:path";
import { plain } from "./plate.ts";

/** A barrier went up: when, in minutes of the week, at which gate, for which car, and which way. */
export type Opening = {
  readonly minute: number;
  readonly gate: string;
  readonly plate: string;
  readonly way: "in" | "out";
};

export type Rules = {
  /** So many openings fit on a page. */
  readonly lines: number;
  /** So many full pages are kept beside the one that is written on. */
  readonly full: number;
};

const parsed = (line: string): Opening | null => {
  const found = /^(\d+) (\w+) (in|out) (.+)$/u.exec(line);
  if (found === null) return null;
  const [, minute = "", gate = "", way, plate = ""] = found;
  return { minute: Number(minute), gate, plate, way: way === "in" ? "in" : "out" };
};

const linesOf = (file: string): readonly string[] =>
  existsSync(file) ? readFileSync(file, "utf8").split("\n").slice(0, -1) : [];

/**
 * The book of the gates. Openings are only ever added to page.0. When that is full it becomes
 * page.1, page.1 becomes page.2, and so on, until the oldest falls out.
 */
export class GateBook {
  readonly #folder: string;
  readonly #rules: Rules;

  constructor(folder: string, rules: Rules = { lines: 1000, full: 6 }) {
    this.#folder = folder;
    this.#rules = rules;
  }

  #page(number: number): string {
    return join(this.#folder, `page.${number}`);
  }

  #turn(): void {
    const { full } = this.#rules;
    rmSync(this.#page(full), { force: true });
    for (let number = full - 1; number >= 0; number -= 1) {
      if (existsSync(this.#page(number))) renameSync(this.#page(number), this.#page(number + 1));
    }
  }

  write({ minute, gate, plate, way }: Opening): void {
    mkdirSync(this.#folder, { recursive: true });
    if (linesOf(this.#page(0)).length >= this.#rules.lines) this.#turn();
    appendFileSync(this.#page(0), `${minute} ${gate} ${way} ${plain(plate)}\n`);
  }

  /** How many pages there are, the open one too. */
  get pages(): number {
    if (!existsSync(this.#folder)) return 0;
    return readdirSync(this.#folder).filter((name) => /^page\.\d+$/u.test(name)).length;
  }

  /** From the oldest to the newest. A line that a crash cut short is passed over. */
  get openings(): readonly Opening[] {
    const numbers = Array.from({ length: this.#rules.full + 1 }, (_, index) => index).toReversed();
    return numbers
      .flatMap((number) => linesOf(this.#page(number)))
      .map(parsed)
      .filter((opening) => opening !== null);
  }

  /** The cars that came in and did not leave, through whatever gate. */
  get inside(): readonly string[] {
    const cars = new Set<string>();
    for (const { plate, way } of this.openings) {
      if (way === "in") cars.add(plate);
      else cars.delete(plate);
    }
    return [...cars];
  }

  /** The hour of the day in which the barriers of a gate go up most, or null without any. */
  busiest(gate: string): number | null {
    const hours = Array.from({ length: 24 }, () => 0);
    for (const opening of this.openings) {
      const hour = Math.floor(opening.minute / 60) % 24;
      if (opening.gate === gate) hours[hour] = (hours[hour] ?? 0) + 1;
    }
    const most = Math.max(...hours);
    return most === 0 ? null : hours.indexOf(most);
  }
}
