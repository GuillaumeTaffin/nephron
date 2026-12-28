/** Six bits for each sign: how ships tell where they are, on the radio. */
const bitsOf = (payload: string): readonly number[] =>
  [...payload].flatMap((sign) => {
    const code = (sign.codePointAt(0) ?? 48) - 48;
    const value = code > 40 ? code - 8 : code;
    return [5, 4, 3, 2, 1, 0].map((bit) => (value >> bit) & 1);
  });

const number = (bits: readonly number[], from: number, length: number): number =>
  bits.slice(from, from + length).reduce((sum, bit) => sum * 2 + bit, 0);

const signed = (bits: readonly number[], from: number, length: number): number => {
  const value = number(bits, from, length);
  return bits[from] === 1 ? value - 2 ** length : value;
};

/** The two signs after the star are all bytes of the sentence, one over the other. */
export const isWhole = (sentence: string): boolean => {
  const [, body = "", sum = ""] = /^[!$]([^*]+)\*([\dA-F]{2})$/u.exec(sentence) ?? [];
  const all = [...body].reduce((so, sign) => so ^ (sign.codePointAt(0) ?? 0), 0);
  return body !== "" && all === Number.parseInt(sum, 16);
};

export type Report = {
  readonly mmsi: string;
  readonly knots: number;
  readonly north: number;
  readonly east: number;
};

/** A report of a place from a ship under way, types 1 to 3. Null for all other sentences. */
export const reportOf = (sentence: string): Report | null => {
  const payload = sentence.split(",")[5];
  if (payload === undefined || !isWhole(sentence)) return null;
  const bits = bitsOf(payload);
  const type = number(bits, 0, 6);
  if (type < 1 || type > 3 || bits.length < 168) return null;
  return {
    mmsi: String(number(bits, 8, 30)).padStart(9, "0"),
    knots: number(bits, 50, 10) / 10,
    east: signed(bits, 61, 28) / 600_000,
    north: signed(bits, 89, 27) / 600_000,
  };
};
