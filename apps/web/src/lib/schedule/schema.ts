import { z } from "zod";

import { SCHEDULE_KINDS } from "@antibody/database/schema/enums";

export const MAXIMUM_WEEKDAY = 6;
export const SCHEDULE_HOUR = 6;

export const WEEKDAY_NAMES = [
  "Sunday",
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
] as const;

export const scheduleKindSchema = z.enum(SCHEDULE_KINDS);

export const scheduleFormSchema = z.object({
  owner: z.string().min(1),
  name: z.string().min(1),
  kind: scheduleKindSchema,
  weekday: z.coerce.number().int().min(0).max(MAXIMUM_WEEKDAY),
});

export type ScheduleKind = z.infer<typeof scheduleKindSchema>;

export type RepositorySchedule = {
  kind: ScheduleKind;
  weekday: number;
};
