import { defineConfig } from "@playwright/test";
export default defineConfig({ testDir: ".", testMatch: "*.e2e.ts", workers: 2, timeout: 8000, expect: { timeout: 1500 }, reporter: process.env.REP ?? undefined });
