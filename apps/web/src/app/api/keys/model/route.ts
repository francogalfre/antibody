import { authenticateRequest } from "@/lib/api/authenticate";
import { respondForbidden, respondInactive } from "@/lib/api/respond";
import { readModelProvider } from "@/lib/keys/model";
import { readPlainApiKey } from "@/lib/keys/store";
import { isAgentJob } from "@/lib/oidc/workflow";
import { findInstalledRepository } from "@/lib/reports/repository";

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

  if (!target.isActive) {
    return respondInactive();
  }

  const provider = await readModelProvider(target.organizationId);
  const apiKey = await readPlainApiKey({
    organizationId: target.organizationId,
    repositoryId: target.repositoryId,
    provider,
  });

  if (!apiKey) {
    return Response.json(
      { error: "No model key is saved for this repository or its organization." },
      { status: STATUS_NOT_FOUND, headers: NO_STORE_HEADERS },
    );
  }

  return Response.json({ provider, key: apiKey }, { headers: NO_STORE_HEADERS });
}
