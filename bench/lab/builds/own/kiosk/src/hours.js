import ms from "ms";

export function isOpen(hour) {
  return hour >= 9 && hour < 18;
}

export function opensIn(hour) {
  if (isOpen(hour)) return "now";
  return ms((((9 - hour) + 24) % 24) * 3600 * 1000, { long: true });
}
