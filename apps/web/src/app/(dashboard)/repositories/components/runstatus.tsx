import { Dot } from "@antibody/ui/dot";

import { formatRelativeTime, humanizeIdentifier } from "@/utils/format";

type RunStatusProperties = {
  status: string | null;
  at: Date | null;
};

export function RunStatus({ status, at }: RunStatusProperties) {
  if (status === null || at === null) {
    return <span className="text-[12px] text-muted">No run yet</span>;
  }

  return (
    <span className="inline-flex items-center gap-1.5 text-[12px] text-muted">
      <Dot isResolved={status === "succeeded"} />
      <span className="capitalize">{humanizeIdentifier(status)}</span>
      <span aria-hidden="true">·</span>
      <time dateTime={at.toISOString()} suppressHydrationWarning>
        {formatRelativeTime(at, new Date())}
      </time>
    </span>
  );
}
