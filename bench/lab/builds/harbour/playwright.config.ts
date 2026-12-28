import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "e2e",
  testMatch: "*.e2e.ts",
  reporter: "line",
  fullyParallel: true,
  workers: 2,
  expect: { timeout: 2000 },
  use: { screenshot: "only-on-failure", trace: "retain-on-failure" },
});
