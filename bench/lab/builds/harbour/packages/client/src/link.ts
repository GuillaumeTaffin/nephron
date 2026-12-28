/** The pages of the desk. The part of the address after "#" says which one is open. */
export type View =
  | { readonly _tag: "Berths" }
  | { readonly _tag: "Tide" }
  | { readonly _tag: "Call"; readonly id: string };

export const viewAt = (hash: string): View => {
  const call = /^#\/calls\/([\w-]+)$/u.exec(hash)?.[1];
  if (call !== undefined) return { _tag: "Call", id: call };
  return hash === "#/tide" ? { _tag: "Tide" } : { _tag: "Berths" };
};

export const addressOf = (view: View): string => {
  switch (view._tag) {
    case "Berths":
      return "#/";
    case "Tide":
      return "#/tide";
    case "Call":
      return `#/calls/${view.id}`;
  }
};
