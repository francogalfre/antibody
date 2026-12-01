import { WEEKDAY_NAMES } from "@/lib/schedule/schema";
import { SCHEDULE_HOUR } from "@/lib/setup/template";

import type { RepositorySchedule } from "@/lib/schedule/schema";

export function describeSchedule(schedule: RepositorySchedule): string {
  const hour = String(SCHEDULE_HOUR).padStart(2, "0");

  if (schedule.kind === "manual") {
    return "Only when you start it from the Actions tab.";
  }

  if (schedule.kind === "daily") {
    return `Every day at ${hour}:00 UTC.`;
  }

  return `Every ${WEEKDAY_NAMES[schedule.weekday]} at ${hour}:00 UTC.`;
}
