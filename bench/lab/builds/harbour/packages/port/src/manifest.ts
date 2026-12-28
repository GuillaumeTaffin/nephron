import { containerOf } from "./container.ts";

export type Item = {
  readonly container: string;
  readonly goods: string;
  readonly tonnes: number;
  /** The class of dangerous goods, "3" or "5.1". */
  readonly hazard: string | null;
};

export type Read = { readonly items: readonly Item[]; readonly wrong: readonly string[] };

/** One container for each line: "CSQU3054383; paint; 12.5 t; class 3". */
export const manifestOf = (text: string): Read => {
  const items: Item[] = [];
  const wrong: string[] = [];
  for (const [index, line] of text.split("\n").entries()) {
    if (line.trim() === "") continue;
    const [number = "", goods = "", weight = "", hazard] = line.split(";").map((it) => it.trim());
    const tonnes = Number(/^([\d.]+) t$/u.exec(weight)?.[1]);
    const container = containerOf(number);
    if (container === null) wrong.push(`Line ${index + 1}: no container number: "${number}"`);
    else if (goods === "" || !(tonnes > 0)) wrong.push(`Line ${index + 1}: no goods or no weight`);
    else {
      items.push({
        container: `${container.owner}${container.number}${container.check}`,
        goods,
        tonnes,
        hazard: hazard?.replace(/^class /u, "") ?? null,
      });
    }
  }
  return { items, wrong };
};

/** Classes that may not stand side by side on the quay. */
const apart: readonly (readonly [string, string])[] = [
  ["1", "3"],
  ["2.1", "5.1"],
  ["3", "5.1"],
  ["4.3", "8"],
];

export const mayTouch = (one: Item, other: Item): boolean =>
  !apart.some(
    ([a, b]) =>
      (one.hazard === a && other.hazard === b) || (one.hazard === b && other.hazard === a),
  );
