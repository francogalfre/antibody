import { Skeleton } from "@antibody/ui/skeleton";

export default function RepositoryLoading() {
  return (
    <main
      className="mx-auto max-w-5xl px-4 py-12 md:px-8"
      aria-busy="true"
      aria-label="Loading repository"
    >
      <Skeleton className="h-9 w-72" />
      <Skeleton className="mt-8 h-24 w-full" />
      <Skeleton className="mt-12 h-10 w-80" />
      <Skeleton className="mt-6 h-48 w-full" />
    </main>
  );
}
