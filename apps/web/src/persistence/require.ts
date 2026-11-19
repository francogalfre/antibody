export function requireRow<TRow>(row: TRow | undefined): TRow {
  if (row === undefined) {
    throw new Error("The database did not return the row it was asked to write.");
  }

  return row;
}
