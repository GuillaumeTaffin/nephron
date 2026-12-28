const codes: readonly string[] =
  "·- -··· -·-· -·· · ··-· --· ···· ·· ·--- -·- ·-·· -- -· --- ·--· --·- ·-· ··· - ··- ···- ·-- -··- -·-- --··".split(
    " ",
  );
const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

/** With the lamp: letters apart by a space, words by a stroke. */
export const morse = (text: string): string =>
  text
    .toUpperCase()
    .split(/\s+/u)
    .map((word) => [...word].map((letter) => codes[letters.indexOf(letter)] ?? "").join(" "))
    .join(" / ");

export const fromMorse = (signal: string): string =>
  signal
    .split(" / ")
    .map((word) =>
      word
        .split(" ")
        .map((code) => letters[codes.indexOf(code)] ?? "?")
        .join(""),
    )
    .join(" ");

/** Single flags, as every ship knows them. */
const flags: Readonly<Record<string, string>> = {
  A: "Diver down, keep clear",
  B: "Dangerous goods",
  G: "I want a pilot",
  H: "Pilot on board",
  O: "Man overboard",
  Q: "My ship is healthy",
};

export const flagMeaning = (flag: string): string | null => flags[flag.toUpperCase()] ?? null;
