type ScopedKeyRow = {
  repositoryId: string | null;
};

export function pickKeyRow<TRow extends ScopedKeyRow>(
  rows: TRow[],
  repositoryId: string | null,
): TRow | null {
  const repositoryRow = repositoryId
    ? rows.find((row) => row.repositoryId === repositoryId)
    : undefined;

  return repositoryRow ?? rows.find((row) => row.repositoryId === null) ?? null;
}
