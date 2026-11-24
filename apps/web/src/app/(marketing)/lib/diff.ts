export type DiffLineKind = "added" | "removed" | "context";

export type DiffLine = {
  kind: DiffLineKind;
  text: string;
};

export type NumberedDiffLine = DiffLine & {
  oldNumber: number | null;
  newNumber: number | null;
};

export type DiffFile = {
  path: string;
  hunk: string;
  oldStart: number;
  newStart: number;
  lines: DiffLine[];
};

export function numberDiffLines(
  lines: DiffLine[],
  oldStart: number,
  newStart: number,
): NumberedDiffLine[] {
  let oldNumber = oldStart;
  let newNumber = newStart;

  return lines.map((line) => {
    const numbered: NumberedDiffLine = {
      ...line,
      oldNumber: line.kind === "added" ? null : oldNumber,
      newNumber: line.kind === "removed" ? null : newNumber,
    };

    oldNumber += line.kind === "added" ? 0 : 1;
    newNumber += line.kind === "removed" ? 0 : 1;

    return numbered;
  });
}

export function countLines(lines: DiffLine[], kind: DiffLineKind): number {
  return lines.filter((line) => line.kind === kind).length;
}
