export type Position = { readonly north: number; readonly east: number };

const degreesOf = (text: string, letters: string): number | null => {
  const found = /^(\d{1,3})°(\d{1,2}(?:\.\d+)?)'([NSEW])$/u.exec(text);
  const [, whole, minutes, letter = ""] = found ?? [];
  const sign = letters.indexOf(letter);
  if (found === null || sign < 0 || Number(minutes) >= 60) return null;
  return (sign === 0 ? 1 : -1) * (Number(whole) + Number(minutes) / 60);
};

/** "53°32.4'N 009°58.8'E", as charts and logs have it. */
export const positionOf = (text: string): Position | null => {
  const [first = "", second = ""] = text.trim().split(/\s+/u);
  const [north, east] = [degreesOf(first, "NS"), degreesOf(second, "EW")];
  if (north === null || east === null || Math.abs(north) > 90 || Math.abs(east) > 180) return null;
  return { north, east };
};

const half = (degrees: number, width: number, letters: string): string => {
  const tenths = Math.round(Math.abs(degrees) * 600);
  const whole = String(Math.floor(tenths / 600)).padStart(width, "0");
  const minutes = ((tenths % 600) / 10).toFixed(1).padStart(4, "0");
  return `${whole}°${minutes}'${letters[degrees < 0 ? 1 : 0] ?? ""}`;
};

export const positionText = ({ north, east }: Position): string =>
  `${half(north, 2, "NS")} ${half(east, 3, "EW")}`;
