# Harbour

A small port: ships, berths, tides, cranes, gates, and a page for the desk. Made to have something
real to build, test and break.

- `packages/port`: the rules. They reach nothing outside: no console, no files, no network.
- `packages/crane`, `radio`, `pass`, `events`, `backup`, `notices`, `gauge`, `roster`: the machines and the books.
- `packages/server` serves the port, `client` follows it, and `desk` shows what `client` hands it.
- `packages/testing`: what the tests share.

`just` lists what there is to do.
