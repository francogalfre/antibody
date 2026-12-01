import { Skeleton } from "@antibody/ui/skeleton";

const ROWS = [0, 1, 2, 3];

export default function RepositoryLoading() {
  return (
    <main
      className="mx-auto max-w-6xl px-4 py-10 md:px-8 md:py-12"
      aria-busy="true"
      aria-label="Loading repository"
    >
      <Skeleton className="h-4 w-32" />
      <div className="mt-4 flex items-center gap-4">
        <Skeleton className="size-12" />
        <div className="grid gap-2">
          <Skeleton className="h-6 w-64" />
          <Skeleton className="h-3 w-20" />
        </div>
      </div>
      <Skeleton className="mt-8 h-20 w-full rounded-panel" />
      <div className="mt-12 flex gap-6">
        <Skeleton className="h-5 w-14" />
        <Skeleton className="h-5 w-20" />
        <Skeleton className="h-5 w-28" />
        <Skeleton className="h-5 w-20" />
      </div>
      <div className="mt-6 grid gap-2">
        {ROWS.map((row) => (
          <Skeleton key={row} className="h-12 w-full" />
        ))}
      </div>
    </main>
  );
}
