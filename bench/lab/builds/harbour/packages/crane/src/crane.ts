import { Data, type Effect } from "effect";

/** A place in the yard: row, column, and how high. */
export type Slot = { readonly row: number; readonly column: number; readonly level: number };

export class CraneError extends Data.TaggedError("CraneError")<{
  readonly reason: "no such box" | "slot taken" | "nothing below" | "out of reach" | "stopped";
}> {}

/** What the port asks of every crane, whoever built it. */
export type Crane = {
  readonly put: (box: string, slot: Slot) => Effect.Effect<void, CraneError>;
  readonly take: (box: string) => Effect.Effect<Slot, CraneError>;
  readonly find: (box: string) => Effect.Effect<Slot | null>;
  readonly boxes: Effect.Effect<readonly string[]>;
  readonly stop: Effect.Effect<void>;
  readonly start: Effect.Effect<void>;
};

export type Reach = { readonly rows: number; readonly columns: number; readonly levels: number };

export type Options = {
  readonly reach: Reach;
  /** The file in which the crane writes what it did. */
  readonly journal: string;
  /** With brakes, a crane that is stopped refuses to move. Without, it goes on by itself. */
  readonly brakes: boolean;
};
