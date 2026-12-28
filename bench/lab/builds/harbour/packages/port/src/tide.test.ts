import { describe, expect, it } from "vite-plus/test";
import { at, shown } from "./clock.ts";
import { heightAt, type Turn, windowsOf } from "./tide.ts";

const monday: readonly Turn[] = [
  { at: at("Mon 00:20"), height: 0.6 },
  { at: at("Mon 06:32"), height: 4.4 },
  { at: at("Mon 12:44"), height: 0.8 },
  { at: at("Mon 18:56"), height: 4.6 },
  { at: at("Tue 01:08"), height: 0.5 },
];

describe("the height of the water", () => {
  it.each([
    ["Mon 00:20", 0.6],
    ["Mon 03:26", 2.5],
    ["Mon 06:32", 4.4],
    ["Mon 12:44", 0.8],
    ["Tue 01:08", 0.5],
  ])("at %s is %d m", (moment, height) => {
    expect(heightAt(monday, at(moment))).toBeCloseTo(height, 5);
  });
  it("is not known before the first turn, nor after the last", () => {
    expect(heightAt(monday, at("Mon 00:00"))).toBeNull();
    expect(heightAt(monday, at("Tue 02:00"))).toBeNull();
    expect(heightAt([], 0)).toBeNull();
  });
  it("stays between the two turns around it", () => {
    for (let moment = at("Mon 00:20"); moment < at("Tue 01:08"); moment += 1) {
      const height = heightAt(monday, moment) ?? -1;
      if (height < 0.5 || height > 4.6) throw new Error(`${shown(moment)}: ${height} m`);
    }
  });
});

describe("the windows of a deep ship", () => {
  it("are around each high water", () => {
    const windows = windowsOf(monday, 3.5);
    expect(windows.map(({ from, to }) => `${shown(from)} to ${shown(to)}`)).toEqual([
      "Mon 04:35 to Mon 08:35",
      "Mon 16:45 to Mon 21:00",
    ]);
  });
  it("are the whole day for a shallow one, and none for one too deep", () => {
    expect(windowsOf(monday, 0)).toEqual([{ from: at("Mon 00:20"), to: at("Tue 01:08") }]);
    expect(windowsOf(monday, 6)).toEqual([]);
    expect(windowsOf([], 1)).toEqual([]);
  });
});
