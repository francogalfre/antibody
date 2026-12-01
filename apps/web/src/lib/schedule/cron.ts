import { SCHEDULE_HOUR } from "@/lib/setup/template";

import type { RepositorySchedule } from "@/lib/schedule/schema";

export function buildScheduleCron(schedule: RepositorySchedule): string | null {
  if (schedule.kind === "manual") {
    return null;
  }

  if (schedule.kind === "daily") {
    return `0 ${SCHEDULE_HOUR} * * *`;
  }

  return `0 ${SCHEDULE_HOUR} * * ${schedule.weekday}`;
}
