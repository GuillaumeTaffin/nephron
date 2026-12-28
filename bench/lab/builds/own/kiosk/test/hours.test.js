import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { isOpen, opensIn } from "../src/hours.js";

describe("the hours", () => {
  it("is open at noon", () => assert.equal(isOpen(12), true));
  it("is closed at night", () => assert.equal(isOpen(22), false));
  it("says how long until it opens", () => assert.equal(opensIn(7), "2 hours"));
});
