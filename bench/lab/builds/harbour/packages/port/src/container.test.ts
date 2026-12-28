import { describe, expect, it } from "vite-plus/test";
import { checkOf, containerOf } from "./container.ts";

describe("the number of a container", () => {
  it.each([
    ["CSQU3054383", 3],
    ["csqu 305438 3", 3],
    ["CSQU 305438-3", 3],
  ])("is read from %j", (text, check) => {
    expect(containerOf(text)).toEqual({ owner: "CSQU", number: "305438", check });
  });
  it.each(["CSQU3054384", "CSQX3054383", "CSQU305438", "3054383", ""])(
    "is not read from %j",
    (text) => {
      expect(containerOf(text)).toBeNull();
    },
  );
  it("tells when two digits have changed places", () => {
    expect(checkOf("CSQU305438")).toBe(3);
    expect(checkOf("CSQU350438")).not.toBe(3);
    expect(checkOf("CSQU304538")).not.toBe(3);
  });
});
