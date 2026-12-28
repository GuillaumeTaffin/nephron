import { spawn } from "node:child_process";
import { text } from "node:stream/consumers";

type Step = { readonly name: string; readonly run: string; readonly help: string };

const steps: readonly Step[] = [
  { name: "format", run: "vp fmt --check", help: "just fix" },
  {
    name: "lint and types",
    run: "effect-tsgo vp check --no-fmt",
    help: "just fix, and by hand what is left: the help line below an error says how",
  },
  { name: "unused code", run: "knip --no-progress", help: "take it out, or use it" },
  { name: "tests", run: "vp test run", help: "just test <file> runs one file" },
  {
    name: "build of the page",
    run: "vp build packages/desk --logLevel error",
    help: "just build shows it alone",
  },
];

const begun = performance.now();
const seconds = (): string => `${((performance.now() - begun) / 1000).toFixed(1)} s`;

/** Says one line for what is well, and the whole output for what is not. */
const check = async ({ name, run, help }: Step): Promise<boolean> => {
  // Both streams on one pipe, so that the lines stay in their order.
  const child = spawn("sh", ["-c", `exec pnpm exec ${run} 2>&1`], {
    stdio: ["ignore", "pipe", "ignore"],
  });
  const [said, code] = await Promise.all([
    text(child.stdout),
    new Promise<number | null>((resolve) => {
      child.on("close", resolve);
    }),
  ]);
  if (code === 0) console.log(`ok    ${name} (${seconds()})`);
  else console.log(`FAIL  ${name} (${seconds()}). To fix: ${help}\n\n${said.trim()}\n`);
  return code === 0;
};

const results = await Promise.all(steps.map(check));
const failed = results.filter((isWell) => !isWell).length;
if (failed === 0) console.log(`All is well, after ${seconds()}.`);
else {
  console.log(`${failed} of ${steps.length} failed.`);
  process.exitCode = 1;
}
