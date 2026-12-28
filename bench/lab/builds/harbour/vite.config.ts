import { defineConfig } from "vite-plus";

const elsewhere = "The rules of the port reach nothing outside: hand the value in. See the README.";

/** A plugin that effect-tsgo brings along. The types of vite-plus do not know its name. */
const effect = "effecttsgo" as "oxc";

export default defineConfig({
  fmt: { ignorePatterns: ["**/dist/**", "pnpm-lock.yaml"] },
  lint: {
    ignorePatterns: ["**/dist/**"],
    plugins: ["eslint", "typescript", "unicorn", "import", "react", "promise", effect],
    categories: { correctness: "error" },
    options: { typeAware: true, typeCheck: true },
    rules: {
      eqeqeq: "error",
      "no-console": "error",
      "no-debugger": "error",
      "no-unused-vars": "error",
      // The texts taken apart here are codes of plain letters.
      "typescript/no-misused-spread": "off",
      "typescript/no-explicit-any": "error",
      "typescript/no-non-null-assertion": "error",
      "typescript/no-floating-promises": "error",
      "typescript/no-unsafe-argument": "error",
      "typescript/no-unsafe-assignment": "error",
      "typescript/no-unsafe-call": "error",
      "typescript/no-unsafe-member-access": "error",
      "typescript/no-unsafe-return": "error",
      "effecttsgo/floating-effect": "error",
      // Files and streams of Effect are marked unstable, and there are no others.
      "effecttsgo/unstable-api-usage": "off",
    },
    overrides: [
      {
        files: ["packages/port/src/**"],
        rules: {
          "no-restricted-globals": [
            "error",
            { name: "console", message: elsewhere },
            { name: "fetch", message: elsewhere },
            { name: "process", message: elsewhere },
          ],
        },
      },
      {
        files: ["packages/desk/src/**", "packages/client/src/**"],
        rules: {
          "no-restricted-imports": [
            "error",
            {
              patterns: [
                {
                  group: ["@harbour/*", "!@harbour/port", "!@harbour/client"],
                  message:
                    "The page shows what @harbour/client hands it and asks no machine itself. See the README.",
                },
              ],
            },
          ],
        },
      },
      {
        files: ["scripts/**", "e2e/**"],
        rules: { "no-console": "off", "no-empty-pattern": "off" },
      },
    ],
  },
  test: { include: ["packages/**/*.test.ts", "scripts/**/*.test.ts"], maxWorkers: 3 },
});
