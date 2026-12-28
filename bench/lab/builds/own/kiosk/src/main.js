import { readFileSync } from "node:fs";
import { opensIn } from "./hours.js";

function load(path) {
  return JSON.parse(readFileSync(path, "utf8"));
}

const config = load(process.argv[2] ?? "kiosk.json");
console.log(`${config.name} opens in ${opensIn(config.hour)}`);
