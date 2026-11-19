import { authenticateRequest } from "@/api/authenticate";
import { respondForbidden } from "@/api/respond";
import { readModelProvider } from "@/keys/model";
import { readPlainApiKey } from "@/keys/store";
import { isAgentJob } from "@/oidc/workflow";
import { findInstalledRepository } from "@/reports/repository";

export const dynamic = "force-dynamic";

const STATUS_NOT_FOUND = 404;
const NO_STORE_HEADERS = { "Cache-Control": "no-store" };

export async function POST(request: Request): Promise<Response> {
  const outcome = await authenticateRequest(request);

  if (!outcome.isAuthenticated) {
    return outcome.response;
  }

  if (!isAgentJob(outcome.claims)) {
    return respondForbidden("Only the agent job can read the model key.");
  }

  const target = await findInstalledRepository(outcome.claims);

  if (!target) {
    return respondForbidden("The repository is not installed.");
  }

  const provider = await readModelProvider(target.organizationId);
  const apiKey = await readPlainApiKey(target.organizationId, provider);

  if (!apiKey) {
    return Response.json(
      { error: "No model key is saved for this organization." },
      { status: STATUS_NOT_FOUND, headers: NO_STORE_HEADERS },
    );
  }

  return Response.json({ provider, key: apiKey }, { headers: NO_STORE_HEADERS });
}
