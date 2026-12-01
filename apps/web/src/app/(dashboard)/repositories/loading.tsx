import { Skeleton } from "@antibody/ui/skeleton";

const SLOTS = [0, 1, 2, 3, 4, 5];

export default function RepositoriesLoading() {
  return (
    <main
      className="mx-auto max-w-6xl px-4 py-10 md:px-8 md:py-12"
      aria-busy="true"
      aria-label="Loading projects"
    >
      <Skeleton className="h-8 w-36" />
      <Skeleton className="mt-3 h-4 w-72" />
      <div className="mt-6 flex gap-3">
        <Skeleton className="h-10 flex-1" />
        <Skeleton className="hidden h-10 w-52 sm:block" />
        <Skeleton className="h-10 w-20" />
      </div>
      <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {SLOTS.map((slot) => (
          <div key={slot} className="grid gap-4 rounded-panel border border-line p-4">
            <div className="flex items-center gap-3">
              <Skeleton className="size-10" />
              <div className="grid flex-1 gap-2">
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-3 w-1/3" />
              </div>
            </div>
            <Skeleton className="h-5 w-2/3" />
            <Skeleton className="h-3 w-full" />
            <Skeleton className="h-5 w-1/2" />
          </div>
        ))}
      </div>
    </main>
  );
}
