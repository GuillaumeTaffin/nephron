export const kinds = ["container", "tanker", "bulk", "ferry", "cruise", "tug"] as const;
export type Kind = (typeof kinds)[number];

export type Ship = {
  readonly id: string;
  readonly name: string;
  readonly flag: string;
  readonly kind: Kind;
  /** In metres. */
  readonly length: number;
  readonly draught: number;
};

const isKind = (text: string): text is Kind => kinds.some((kind) => kind === text);

/** The id of a ship in links and events: "MV Northern Star" is "northern-star". */
export const idOf = (name: string): string =>
  name
    .toLowerCase()
    .replace(/^(mv|ms|mt|ss) /u, "")
    .replaceAll(/[^a-z0-9]+/gu, "-")
    .replaceAll(/^-|-$/gu, "");

/** A line of the arrivals list: "Alma, NO, tanker, 183 m, 11.2 m". */
export const shipOf = (line: string): Ship | null => {
  const [name, flag, kind, length, draught] = line.split(",").map((part) => part.trim());
  if (name === undefined || name === "" || flag === undefined || kind === undefined) return null;
  const metres = (text: string | undefined): number =>
    Number(/^([\d.]+) m$/u.exec(text ?? "")?.[1]);
  const [long, deep] = [metres(length), metres(draught)];
  if (!/^[A-Z]{2}$/u.test(flag) || !isKind(kind) || !(long > 0) || !(deep > 0)) return null;
  return { id: idOf(name), name, flag, kind, length: long, draught: deep };
};

export const shipLine = (ship: Ship): string =>
  `${ship.name}, ${ship.flag}, ${ship.kind}, ${ship.length} m, ${ship.draught} m`;
