import { marked } from "marked";

/** The first line of a notice with text in it, without the marks of Markdown. */
const firstLine = (text: string): string => {
  const html = marked.parse(text, { async: false });
  const plain = html
    .replaceAll(/<img [^>]*alt="([^"]*)"[^>]*>/gu, "$1")
    .replaceAll(/<[^>]+>/gu, "");
  return (
    plain
      .split("\n")
      .find((line) => line.trim() !== "")
      ?.trim() ?? ""
  );
};

/** Cuts between two words, and says with "…" that something is missing. */
export const shortened = (text: string, most: number): string => {
  if (text.length <= most) return text;
  const space = text.lastIndexOf(" ", most);
  return `${text.slice(0, space > 0 ? space : most).replace(/[\s,;:]+$/u, "")}…`;
};

/** The headline of a notice to mariners, for the board at the gate and for the list. */
export const headlineOf = (text: string): string => shortened(firstLine(text), 64) || "Notice";
