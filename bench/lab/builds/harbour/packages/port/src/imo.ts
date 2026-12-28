/** The number that a ship keeps for life: six digits and a check digit. */
export const checkDigitOf = (six: string): number =>
  [...six].reduce((sum, digit, index) => sum + Number(digit) * (7 - index), 0) % 10;

export const isImo = (text: string): boolean => {
  const digits = /^(?:IMO )?(\d{7})$/u.exec(text)?.[1];
  return digits !== undefined && checkDigitOf(digits.slice(0, 6)) === Number(digits[6]);
};
