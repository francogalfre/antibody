import type { GateDecision, GateRequest } from "@/lib/gate/schema";

const MANUAL_EVENT_NAME = "workflow_dispatch";

function isScheduledToday(request: GateRequest): boolean {
  const { kind, weekday } = request.schedule;

  if (kind === "daily") {
    return true;
  }

  return kind === "weekly" && weekday === request.now.getUTCDay();
}

export function decideRun(request: GateRequest): GateDecision {
  if (!request.isActive) {
    return { shouldRun: false, reason: "inactive" };
  }

  if (request.eventName === MANUAL_EVENT_NAME || isScheduledToday(request)) {
    return { shouldRun: true, reason: "active" };
  }

  return { shouldRun: false, reason: "unscheduled" };
}
