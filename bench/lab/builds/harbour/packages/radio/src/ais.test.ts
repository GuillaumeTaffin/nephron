import { expect, it } from "vite-plus/test";
import { isWhole, reportOf } from "./ais.ts";

const sentence = "!AIVDM,1,1,,B,177KQJ5000G?tO`K>RA1wUbN0TKH,0*5C";

it("reads who, where and how fast", () => {
  const report = reportOf(sentence);
  expect(report?.mmsi).toBe("477553000");
  expect(report?.knots).toBe(0);
  expect(report?.north).toBeCloseTo(47.58283, 4);
  expect(report?.east).toBeCloseTo(-122.34583, 4);
});

it.each([
  "",
  "!AIVDM,1,1,,B,177KQJ5000G?tO`K>RA1wUbN0TKH,0*5D",
  "!AIVDM,1,1,,B,177KQJ5000G?tO`K>RA1wUbN0TKH,0",
  "$GPGLL,4916.45,N,12311.12,W,225444,A*31",
])("reads nothing from %j", (text) => {
  expect(reportOf(text)).toBeNull();
});

it("tells a whole sentence by its sum", () => {
  expect(isWhole(sentence)).toBe(true);
  expect(isWhole(sentence.replace("177", "178"))).toBe(false);
});
