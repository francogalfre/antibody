import type { RepositorySchedule } from "@/lib/schedule/schema";

export type GateReason = "active" | "inactive" | "unscheduled";

export type GateDecision = {
  shouldRun: boolean;
  reason: GateReason;
};

export type GateRequest = {
  isActive: boolean;
  schedule: RepositorySchedule;
  eventName: string;
  now: Date;
};
