import { authenticateRequest } from "@/lib/api/authenticate";
import { respondForbidden } from "@/lib/api/respond";
import { decideRun } from "@/lib/gate/decide";
import { readRepositorySchedule } from "@/lib/gate/read";
import { isAgentJob } from "@/lib/oidc/workflow";
import { findInstalledRepository } from "@/lib/reports/repository";

export const dynamic = "force-dynamic";

export async function POST(request: Request): Promise<Response> {
  const outcome = await authenticateRequest(request);

  if (!outcome.isAuthenticated) {
    return outcome.response;
  }

  if (!isAgentJob(outcome.claims)) {
    return respondForbidden("Only the agent job can ask whether to run.");
  }

  const target = await findInstalledRepository(outcome.claims);

  if (!target) {
    return respondForbidden("The repository is not installed.");
  }

  const decision = decideRun({
    isActive: target.isActive,
    schedule: await readRepositorySchedule(target),
    eventName: outcome.claims.event_name,
    now: new Date(),
  });

  return Response.json({ should_run: decision.shouldRun, reason: decision.reason });
}
