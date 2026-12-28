/** A small port, for the tests of this package and for the page before the server answers. */
import type { Berth } from "./berth.ts";
import type { Ship } from "./ship.ts";

export const ships = {
  alma: { id: "alma", name: "Alma", flag: "NO", kind: "tanker", length: 183, draught: 11.2 },
  "northern-star": {
    id: "northern-star",
    name: "Northern Star",
    flag: "DK",
    kind: "container",
    length: 366,
    draught: 15.5,
  },
  kestrel: {
    id: "kestrel",
    name: "Kestrel",
    flag: "GB",
    kind: "container",
    length: 148,
    draught: 8.6,
  },
  selma: { id: "selma", name: "Selma", flag: "DE", kind: "ferry", length: 121, draught: 5.4 },
} as const satisfies Readonly<Record<string, Ship>>;

export const berths = {
  K1: { id: "K1", quay: "Kanal", length: 420, depth: 16.5, takes: ["container"] },
  K2: { id: "K2", quay: "Kanal", length: 210, depth: 11, takes: ["container", "bulk"] },
  O1: { id: "O1", quay: "Oil pier", length: 240, depth: 13, takes: ["tanker"] },
  O2: { id: "O2", quay: "Oil pier", length: 280, depth: 14.5, takes: ["tanker"] },
  F1: { id: "F1", quay: "City", length: 160, depth: 7, takes: ["ferry", "cruise"] },
} as const satisfies Readonly<Record<string, Berth>>;
