import { copyFileSync, existsSync, mkdirSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { NodeFileSystem } from "@effect/platform-node";
import { backUp } from "@harbour/backup";
import { GateBook } from "@harbour/pass";
import { morse, spoken } from "@harbour/port";
import { Effect } from "effect";
import { morning } from "./desk.ts";
import { serve } from "./serve.ts";

const home = process.env["HARBOUR_HOME"] ?? join(homedir(), ".local/share/harbour");
const events = join(home, "events.jsonl");
const archive = join(home, "archive");
const gates = join(home, "gates");
const say = (text: string): void => void process.stdout.write(`${text}\n`);

const [verb = "run", ...rest] = process.argv.slice(2);
mkdirSync(home, { recursive: true });

switch (verb) {
  case "run": {
    const page = resolve(import.meta.dirname, "../../desk/dist");
    const { address } = await serve({ page, events, port: Number(rest[0] ?? 4711), say });
    say(`The port is at ${address}`);
    break;
  }
  case "archive": {
    if (!existsSync(events)) {
      say("There is no event book yet");
      break;
    }
    const day = new Date().toISOString().slice(0, 10);
    const done = await Effect.runPromise(
      backUp(events, archive, day).pipe(Effect.provide(NodeFileSystem.layer)),
    );
    say(`${done.kept} days in the archive, ${done.removed} thrown out`);
    break;
  }
  case "shelf":
    say(readdirSync(archive).join("\n"));
    break;
  case "reopen":
    copyFileSync(join(archive, `events-${rest[0] ?? ""}.jsonl`), events);
    break;
  case "gate": {
    const [gate = "north", plate = "", way = "in"] = rest;
    const book = new GateBook(gates);
    const now = new Date();
    const minute = ((now.getDay() + 6) % 7) * 1440 + now.getHours() * 60 + now.getMinutes();
    book.write({ minute, gate, plate, way: way === "out" ? "out" : "in" });
    say(`${book.inside.length} cars inside`);
    break;
  }
  case "spell":
    say(spoken(rest[0] ?? ""));
    break;
  case "lamp":
    say(morse(rest.join(" ")));
    break;
  case "morning":
    say(JSON.stringify(await Effect.runPromise(morning(gates, join(home, "crane.log")))));
    break;
  default:
    say(`No such verb: ${verb}`);
    process.exitCode = 1;
}
