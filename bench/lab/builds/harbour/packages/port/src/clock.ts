/** Moments of the port are minutes since Monday 00:00. The plan of a week needs no dates. */
const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] as const;

export const week = 7 * 24 * 60;

/** "Tue 06:40" as minutes since Monday 00:00, or null when it is no moment. */
export const minutesOf = (text: string): number | null => {
  const found = /^(\w{3}) (\d\d):(\d\d)$/u.exec(text.trim());
  if (found === null) return null;
  const day = days.findIndex((name) => name === found[1]);
  const [hour, minute] = [Number(found[2]), Number(found[3])];
  if (day < 0 || hour > 23 || minute > 59) return null;
  return (day * 24 + hour) * 60 + minute;
};

/** The same as minutesOf, for moments written in code. */
export const at = (text: string): number => {
  const minutes = minutesOf(text);
  if (minutes === null) throw new Error(`No moment of the week: "${text}"`);
  return minutes;
};

export const shown = (minutes: number): string => {
  const inWeek = ((minutes % week) + week) % week;
  const hour = Math.floor(inWeek / 60) % 24;
  const two = (value: number): string => String(value).padStart(2, "0");
  return `${days[Math.floor(inWeek / 1440)] ?? ""} ${two(hour)}:${two(inWeek % 60)}`;
};

/** "2 h 05", "45 min". */
export const lasting = (minutes: number): string => {
  if (minutes < 60) return `${minutes} min`;
  const rest = minutes % 60;
  return rest === 0
    ? `${Math.floor(minutes / 60)} h`
    : `${Math.floor(minutes / 60)} h ${String(rest).padStart(2, "0")}`;
};

export type Span = { readonly from: number; readonly to: number };

export const overlaps = (one: Span, other: Span): boolean =>
  one.from < other.to && other.from < one.to;
