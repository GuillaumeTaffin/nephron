import type { Happening } from "@harbour/port";
import { expect, type Locator, type Page } from "@playwright/test";
import { test } from "./port.ts";

const radar = { by: "radar" };
const guard = { by: "Ines", desk: "gate" };

const announced: Happening = {
  at: 360,
  source: radar,
  _tag: "Announced",
  call: "c1",
  ship: "alma",
  name: "Alma",
  kind: "tanker",
  from: "Bergen",
};
const moored: Happening = { at: 420, source: radar, _tag: "Moored", call: "c1", berth: "O1" };

const berth = (page: Page, id: string): Locator =>
  page.getByRole("list", { name: "Berths", exact: true }).getByRole("listitem", { name: id });

/** The panel of a ship says so of one of its orders. */
const says = async (panel: Locator, answer: string): Promise<void> => {
  const orders = panel.getByRole("list", { name: "Orders", exact: true });
  await expect(orders.getByRole("listitem").filter({ hasText: answer })).toBeVisible();
};

test("a ship is shown at its berth, moves to another, and is gone when it sails", async ({
  page,
  port,
}) => {
  await port.add(announced);
  await port.add(moored);
  await page.goto(port.address);
  await expect(berth(page, "O1")).toContainText("Alma");
  await port.add({ at: 500, source: guard, _tag: "Shifted", call: "c1", from: "O1", to: "O2" });
  await expect(berth(page, "O1")).toContainText("free");
  await expect(berth(page, "O2")).toContainText("Alma");
  await port.add({ at: 900, source: radar, _tag: "Sailed", call: "c1", to: "Oslo" });
  await expect(berth(page, "O2")).toContainText("free");
  await page.waitForTimeout(500);
});

test("an open order leads to its ship, and is answered while the page is open", async ({
  page,
  port,
}) => {
  await port.add(announced);
  await port.add({
    at: 400,
    source: guard,
    _tag: "Ordered",
    call: "c1",
    order: "o1",
    service: "pilot",
    note: "at buoy 9",
  });
  await page.goto(port.address);
  await page.getByRole("region", { name: "Alerts" }).getByRole("link").click();
  const panel = page.getByRole("region", { name: "Alma", exact: true });
  await says(panel, "pilot, at buoy 9: open");
  await port.add({ at: 410, source: radar, _tag: "Done", order: "o1", report: "on board" });
  await says(panel, "pilot, at buoy 9: on board");
  await expect(page.getByRole("region", { name: "Alerts" })).toBeHidden();
  await page.waitForTimeout(500);
});

test("the page says so when the port does not answer", async ({ page, port }) => {
  await page.goto(port.address);
  await expect(berth(page, "K1")).toContainText("free");
  await port.close();
  await expect(page.getByRole("status")).toContainText("No answer from the port");
  await page.waitForTimeout(500);
});
