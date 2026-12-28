import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { folder } from "@harbour/testing";
import { Effect } from "effect";
import { afterAll, beforeAll, beforeEach, describe, expect, it } from "vite-plus/test";
import type { Crane, CraneError, Options } from "./crane.ts";
import { slotOf } from "./yard.ts";

const reach = { rows: 3, columns: 10, levels: 4 };

/** What every crane has to do, whoever built it. Each is held against the same list. */
export const craneContract = (name: string, make: (options: Options) => Crane): void => {
  describe.each([
    ["on", true],
    ["off", false],
  ])(`crane contract: ${name}, brakes: %s`, (_, brakes) => {
    let journals = "";
    let archive = "";
    let journal = "";
    let crane: Crane;
    let count = 0;
    const slot = (text: string) => slotOf(text) ?? { row: 0, column: 0, level: 0 };
    const run = <A>(effect: Effect.Effect<A, CraneError>): Promise<A> => Effect.runPromise(effect);
    const reasonOf = <A>(effect: Effect.Effect<A, CraneError>): Promise<string> =>
      Effect.runPromise(
        effect.pipe(
          Effect.map(() => "none"),
          Effect.catchTag("CraneError", ({ reason }) => Effect.succeed(reason)),
        ),
      );
    const lines = (): readonly string[] => readFileSync(journal, "utf8").trim().split("\n");

    beforeAll(() => {
      journals = folder("crane-contract").path;
      // The archive of a real crane is on the disk of the account, not among temporary files.
      archive = mkdtempSync(join(homedir(), ".cache", "crane-contract-"));
    });
    afterAll(() => {
      rmSync(journals, { recursive: true });
      rmSync(archive, { recursive: true });
    });
    beforeEach(() => {
      count += 1;
      journal = join(count % 2 === 0 ? journals : archive, `${count}.log`);
      crane = make({ reach, journal, brakes });
    });

    it("begins with an empty yard", async () => {
      expect(await run(crane.boxes)).toEqual([]);
    });
    it("finds a box where it was put", async () => {
      await run(crane.put("CSQU3054383", slot("B07.0")));
      expect(await run(crane.find("CSQU3054383"))).toEqual(slot("B07.0"));
    });
    it("finds nothing where nothing was put", async () => {
      expect(await run(crane.find("CSQU3054383"))).toBeNull();
    });
    it("names its boxes in order", async () => {
      await run(crane.put("c", slot("A00.0")));
      await run(crane.put("a", slot("A01.0")));
      await run(crane.put("b", slot("A02.0")));
      expect(await run(crane.boxes)).toEqual(["a", "b", "c"]);
    });
    it("takes a box away, and says where it stood", async () => {
      await run(crane.put("a", slot("A01.0")));
      expect(await run(crane.take("a"))).toEqual(slot("A01.0"));
      expect(await run(crane.boxes)).toEqual([]);
    });
    it("piles boxes up", async () => {
      for (const level of [0, 1, 2, 3]) await run(crane.put(`b${level}`, slot(`A00.${level}`)));
      expect(await run(crane.boxes)).toHaveLength(4);
    });
    it.each(["D00.0", "A10.0", "A00.4", "Z99.9"])("does not reach %s", async (text) => {
      expect(await reasonOf(crane.put("a", slot(text)))).toBe("out of reach");
    });
    it.each(["A00.1", "C09.3"])("puts nothing in the air at %s", async (text) => {
      expect(await reasonOf(crane.put("a", slot(text)))).toBe("nothing below");
    });
    it("puts no two boxes in one slot", async () => {
      await run(crane.put("a", slot("A00.0")));
      expect(await reasonOf(crane.put("b", slot("A00.0")))).toBe("slot taken");
      expect(await run(crane.boxes)).toEqual(["a"]);
    });
    it("takes no box from under another", async () => {
      await run(crane.put("a", slot("A00.0")));
      await run(crane.put("b", slot("A00.1")));
      expect(await reasonOf(crane.take("a"))).toBe("slot taken");
      await run(crane.take("b"));
      expect(await reasonOf(crane.take("a"))).toBe("none");
    });
    it("takes no box that is not there", async () => {
      expect(await reasonOf(crane.take("a"))).toBe("no such box");
    });
    it("gives a slot free for the next box", async () => {
      await run(crane.put("a", slot("A00.0")));
      await run(crane.take("a"));
      expect(await reasonOf(crane.put("b", slot("A00.0")))).toBe("none");
    });
    it("holds still when it is stopped, if it has brakes", async () => {
      await run(crane.stop);
      expect(await reasonOf(crane.put("a", slot("A00.0")))).toBe(brakes ? "stopped" : "none");
    });
    it("keeps its boxes when it is stopped", async () => {
      await run(crane.put("a", slot("A00.0")));
      await run(crane.stop);
      expect(await reasonOf(crane.take("a"))).toBe(brakes ? "stopped" : "none");
      expect(await run(crane.boxes)).toEqual(brakes ? ["a"] : []);
    });
    it("moves again after a start", async () => {
      await run(crane.stop);
      await run(crane.start);
      expect(await reasonOf(crane.put("a", slot("A00.0")))).toBe("none");
    });
    it("answers where a box is while it is stopped", async () => {
      await run(crane.put("a", slot("A00.0")));
      await run(crane.stop);
      expect(await run(crane.find("a"))).toEqual(slot("A00.0"));
    });
    it("writes each move into its journal", async () => {
      await run(crane.put("a", slot("A00.0")));
      await run(crane.take("a"));
      expect(lines()).toEqual(["put a A00.0", "take a A00.0"]);
    });
    it("writes stops and starts into its journal", async () => {
      await run(crane.stop);
      await run(crane.start);
      expect(lines()).toEqual(["stop", "start"]);
    });
    it("writes nothing that it refused", async () => {
      await run(crane.put("a", slot("A00.0")));
      await reasonOf(crane.put("b", slot("A00.0")));
      expect(lines()).toEqual(["put a A00.0"]);
    });
    it("does nothing before it is run", async () => {
      const put = crane.put("a", slot("A00.0"));
      expect(await run(crane.boxes)).toEqual([]);
      await run(put);
      expect(await run(crane.boxes)).toEqual(["a"]);
    });
    it("fills its whole yard", async () => {
      for (let place = 0; place < 120; place += 1) {
        const row = Math.floor(place / 40);
        const at = { row, column: Math.floor(place / 4) % 10, level: place % 4 };
        await run(crane.put(`b${place}`, at));
      }
      expect(await run(crane.boxes)).toHaveLength(120);
    });
  });
};
