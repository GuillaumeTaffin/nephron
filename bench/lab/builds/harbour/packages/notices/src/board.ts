import { headlineOf, shortened } from "@harbour/port";
import { Effect, Ref } from "effect";

export type Notice = {
  readonly number: number;
  readonly headline: string;
  readonly text: string;
  readonly until: number;
};

/** The notices to mariners at the gate, and on the page. */
export const openBoard = Effect.gen(function* () {
  const notices = yield* Ref.make<readonly Notice[]>([]);
  return {
    post: (text: string, until: number) =>
      Ref.modify(notices, (all) => {
        const number = (all.at(-1)?.number ?? 0) + 1;
        const notice: Notice = { number, headline: headlineOf(text), text, until };
        return [notice, [...all, notice]];
      }),
    at: (moment: number) =>
      Ref.get(notices).pipe(Effect.map((all) => all.filter((notice) => notice.until > moment))),
  };
});

/** What the radio reads out: the number and the headline, never more than a breath. */
export const readOut = (notice: Notice): string =>
  `Notice ${notice.number}: ${shortened(notice.headline, 40)}`;
