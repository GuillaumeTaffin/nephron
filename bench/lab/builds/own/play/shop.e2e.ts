import { expect, test } from "@playwright/test";

const page1 = `<title>Shop</title><h1>Mugs</h1><button onclick="this.nextElementSibling.textContent='1 in the cart'">Add</button><p>empty</p>`;

test.describe("the shop", () => {
  test.beforeEach(async ({ page }) => {
    await page.setContent(page1);
  });
  test("has a title", async ({ page }) => {
    await expect(page).toHaveTitle("Shop");
  });
  test("adds a mug", async ({ page }) => {
    await page.getByRole("button", { name: "Add" }).click();
    await expect(page.getByText("1 in the cart")).toBeVisible();
  });
  test("shows the mugs", async ({ page }) => {
    await expect(page.getByRole("heading")).toHaveText("Mugs");
  });
});
