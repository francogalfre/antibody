import { respondBadRequest, respondForbidden, respondInactive } from "@/lib/api/respond";
import { PUBLISH_PERMISSIONS } from "@/lib/github/permissions";
import { isPublishJob } from "@/lib/oidc/workflow";
import { publishBodySchema } from "@/lib/publish/schema";

import type { PublishDependencies } from "@/lib/publish/schema";

const STATUS_NOT_FOUND = 404;
const STATUS_TOO_MANY_REQUESTS = 429;
const NO_STORE_HEADERS = { "Cache-Control": "no-store" };
const TOKEN_ISSUED_EVENT = "publish_token_issued";

function respondPlain(message: string, status: number): Response {
  return Response.json({ error: message }, { status, headers: NO_STORE_HEADERS });
}

async function readRepository(request: Request): Promise<string | null> {
  const body = await request.json().catch(() => null);
  const parsed = publishBodySchema.safeParse(body);

  return parsed.success ? parsed.data.repository : null;
}

export async function issuePublishToken(
  request: Request,
  dependencies: PublishDependencies,
): Promise<Response> {
  const outcome = await dependencies.authenticate(request);

  if (!outcome.isAuthenticated) {
    return outcome.response;
  }

  if (!isPublishJob(outcome.claims)) {
    return respondForbidden("Only the publish job can read the repository token.");
  }

  const repository = await readRepository(request);

  if (!repository) {
    return respondBadRequest("The body must be { repository: owner/name }.");
  }

  if (repository !== outcome.claims.repository) {
    return respondForbidden("The repository does not match the token.");
  }

  if (!dependencies.limiter.isAllowed(repository)) {
    return respondPlain("Too many token requests for this repository.", STATUS_TOO_MANY_REQUESTS);
  }

  const installation = await dependencies.findInstallation(outcome.claims);

  if (installation === null) {
    return respondPlain("The Antibody app is not installed on this repository.", STATUS_NOT_FOUND);
  }

  if (!installation.isActive) {
    return respondInactive();
  }

  const { installationId } = installation;

  const [, repositoryName = ""] = repository.split("/");

  const credential = await dependencies.mintCredential({
    installationId,
    permissions: PUBLISH_PERMISSIONS,
    repositoryName,
  });

  dependencies.logger.info(TOKEN_ISSUED_EVENT, {
    repository,
    installationId,
    expiresAt: credential.expiresAt,
  });

  return Response.json(
    { token: credential.token, expires_at: credential.expiresAt },
    { headers: NO_STORE_HEADERS },
  );
}
