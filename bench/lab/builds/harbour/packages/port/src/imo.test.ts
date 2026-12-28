import { expect, it } from "vite-plus/test";
import { checkDigitOf, isImo } from "./imo.ts";

it.each(["9074729", "IMO 9074729", "IMO 9319466", "8814275"])("accepts %s", (text) => {
  expect(isImo(text)).toBe(true);
});

it.each(["9074728", "907472", "90747290", "IMO9074729", "imo 9074729", ""])(
  "refuses %j",
  (text) => {
    expect(isImo(text)).toBe(false);
  },
);

it("finds one check digit for each six digits", () => {
  for (let number = 100_000; number < 125_000; number += 1) {
    const six = String(number);
    const right = Array.from({ length: 10 }, (_, last) => isImo(`${six}${last}`));
    expect(right.filter(Boolean)).toHaveLength(1);
    expect(right[checkDigitOf(six)]).toBe(true);
  }
});
