import { Skeleton } from "@antibody/ui/skeleton";

export default function RepositoriesLoading() {
  return (
    <main
      className="mx-auto max-w-5xl px-4 py-12 md:px-8"
      aria-busy="true"
      aria-label="Loading projects"
    >
      <Skeleton className="h-9 w-40" />
      <Skeleton className="mt-8 h-10 w-full" />
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {[0, 1, 2, 3, 4, 5].map((slot) => (
          <Skeleton key={slot} className="h-32 rounded-panel" />
        ))}
      </div>
    </main>
  );
}
