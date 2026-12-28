const words: Readonly<Record<string, string>> = {
  A: "Alfa",
  B: "Bravo",
  C: "Charlie",
  D: "Delta",
  E: "Echo",
  F: "Foxtrot",
  G: "Golf",
  H: "Hotel",
  I: "India",
  J: "Juliett",
  K: "Kilo",
  L: "Lima",
  M: "Mike",
  N: "November",
  O: "Oscar",
  P: "Papa",
  Q: "Quebec",
  R: "Romeo",
  S: "Sierra",
  T: "Tango",
  U: "Uniform",
  V: "Victor",
  W: "Whiskey",
  X: "X-ray",
  Y: "Yankee",
  Z: "Zulu",
};
const digits = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"];

/** A call sign as it is said on the radio. */
export const spoken = (sign: string): string =>
  [...sign.toUpperCase()]
    .map((letter) => words[letter] ?? digits[Number(letter)] ?? letter)
    .join(" ");

const flags: readonly (readonly [RegExp, string])[] = [
  [/^L[A-N]/u, "NO"],
  [/^O[U-Z]/u, "DK"],
  [/^P[A-I]/u, "NL"],
  [/^D[A-R]/u, "DE"],
  [/^[GM]/u, "GB"],
  [/^F/u, "FR"],
  [/^S[V-Z]/u, "GR"],
];

export const flagOf = (sign: string): string | null =>
  flags.find(([start]) => start.test(sign.toUpperCase()))?.[1] ?? null;
