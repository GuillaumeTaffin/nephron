/** Milliseconds until the page asks again: longer each time, and never more than half a minute. */
export const waitAfter = (tries: number): number => Math.min(30_000, 500 * 2 ** tries);
