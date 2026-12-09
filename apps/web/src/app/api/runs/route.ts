import { reportSchema } from "@antibody/contracts/report";

import { authenticateRequest } from "@/lib/api/authenticate";
import { respondBadRequest, respondForbidden, respondInactive } from "@/lib/api/respond";
import { mapReportToDrafts } from "@/lib/reports/map";
import { findInstalledRepository } from "@/lib/reports/repository";
import { storeReport } from "@/lib/reports/store";

export const dynamic = "force-dynamic";

const STATUS_CREATED = 201;

export async function POST(request: Request): Promise<Response> {
  const outcome = await authenticateRequest(request);

  if (!outcome.isAuthenticated) {
    return outcome.response;
  }

  const parsed = reportSchema.safeParse(await request.json().catch(() => null));

  if (!parsed.success) {
    return respondBadRequest("The body is not a valid run report.");
  }

  if (parsed.data.repository !== outcome.claims.repository) {
    return respondForbidden("The report names a different repository than the token.");
  }

  const target = await findInstalledRepository(outcome.claims);

  if (!target) {
    return respondForbidden("The repository is not installed.");
  }

  if (!target.isActive) {
    return respondInactive();
  }

  const runId = await storeReport(target, mapReportToDrafts(parsed.data));

  return Response.json({ run_id: runId }, { status: STATUS_CREATED });
}
