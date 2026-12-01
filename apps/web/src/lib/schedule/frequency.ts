import type { ScheduleKind } from "@/lib/schedule/schema";

const DAYS_BY_KIND = {
  daily: 1,
  weekly: 7,
  manual: 30,
} satisfies Record<ScheduleKind, number>;

export function deriveFrequencyInDays(kind: ScheduleKind): number {
  return DAYS_BY_KIND[kind];
}
