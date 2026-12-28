import { Effect } from "effect";
import { expect, it } from "vite-plus/test";
import { openBoard, readOut } from "./board.ts";

it("numbers its notices, and takes down those that are over", async () => {
  const program = Effect.gen(function* () {
    const board = yield* openBoard;
    yield* board.post("# Buoy 14 is adrift", 100);
    const second = yield* board.post("The north channel is closed, and the south one too", 200);
    return { second, first: yield* board.at(50), later: yield* board.at(150) };
  });
  const { second, first, later } = await Effect.runPromise(program);
  expect(first.map((notice) => notice.headline)[0]).toBe("Buoy 14 is adrift");
  expect(later).toEqual([second]);
  expect(readOut(second)).toBe("Notice 2: The north channel is closed, and the…");
});
