import { createReadStream, existsSync, statSync } from "node:fs";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import type { AddressInfo } from "node:net";
import { extname, join, normalize } from "node:path";
import { text } from "node:stream/consumers";
import { NodeFileSystem } from "@effect/platform-node";
import { eventOf, openStore } from "@harbour/events";
import type { Happening } from "@harbour/port";
import { Effect } from "effect";

const types: Readonly<Record<string, string>> = {
  ".css": "text/css",
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript",
  ".woff2": "font/woff2",
};

export type Options = {
  /** The built page. */
  readonly page: string;
  /** The file with the events. */
  readonly events: string;
  readonly port: number;
  /** Said once for each beat of the line, so that a person sees that it is alive. */
  readonly say?: (text: string) => void;
  readonly beat?: number;
};

export type Served = {
  readonly address: string;
  readonly add: (event: Happening) => Promise<number>;
  readonly close: () => Promise<void>;
};

/** Gives the page, tells it the events as they come, and takes new ones. */
export const serve = async (options: Options): Promise<Served> => {
  const { page, events, port, say, beat = 15_000 } = options;
  const store = await Effect.runPromise(
    openStore(events).pipe(Effect.provide(NodeFileSystem.layer)),
  );
  const listeners = new Set<ServerResponse>();
  const send = (to: ServerResponse, number: number, event: Happening): void => {
    to.write(`id: ${number}\ndata: ${JSON.stringify(event)}\n\n`);
  };
  const add = async (event: Happening): Promise<number> => {
    const number = await Effect.runPromise(
      store.add(event).pipe(Effect.provide(NodeFileSystem.layer)),
    );
    for (const listener of listeners) send(listener, number, event);
    return number;
  };
  const answer = async (request: IncomingMessage, response: ServerResponse): Promise<void> => {
    const { pathname } = new URL(request.url ?? "/", "http://harbour");
    if (pathname === "/events" && request.method === "POST") {
      const event = eventOf(await text(request));
      if (event === null) response.writeHead(400).end("This is no event of the port.\n");
      else response.writeHead(201).end(`${await add(event)}\n`);
      return;
    }
    if (pathname === "/events") {
      response.writeHead(200, { "content-type": "text/event-stream" });
      for (const { number, event } of store.after(Number(request.headers["last-event-id"] ?? 0))) {
        send(response, number, event);
      }
      listeners.add(response);
      response.on("close", () => listeners.delete(response));
      return;
    }
    const file = join(page, normalize(pathname === "/" ? "/index.html" : pathname));
    if (!file.startsWith(page) || !existsSync(file) || !statSync(file).isFile()) {
      response.writeHead(404).end("Not found.\n");
      return;
    }
    response.writeHead(200, { "content-type": types[extname(file)] ?? "text/plain" });
    createReadStream(file).pipe(response);
  };
  const server = createServer((request, response) => {
    answer(request, response).catch((error: unknown) => {
      say?.(String(error));
      response.destroy();
    });
  });
  const timer = setInterval(() => {
    say?.("");
    for (const listener of listeners) listener.write(": beat\n\n");
  }, beat);
  await new Promise<void>((resolve) => {
    server.listen(port, "127.0.0.1", resolve);
  });
  const { port: taken } = server.address() as AddressInfo;
  return {
    address: `http://127.0.0.1:${taken}`,
    add,
    close: () => {
      clearInterval(timer);
      server.closeAllConnections();
      return new Promise((resolve) => {
        server.close(() => resolve());
      });
    },
  };
};
