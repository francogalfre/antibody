import { authenticateRequest } from "@/lib/api/authenticate";
import { mintInstallationCredential } from "@/lib/github/token";
import { findInstallationId } from "@/lib/publish/installation";
import { issuePublishToken } from "@/lib/publish/issue";
import { createPublishLimiter } from "@/lib/publish/limiter";
import { createStandardLogger } from "@/lib/publish/logger";

export const dynamic = "force-dynamic";

const limiter = createPublishLimiter(() => Date.now());
const logger = createStandardLogger();

export async function POST(request: Request): Promise<Response> {
  return issuePublishToken(request, {
    authenticate: authenticateRequest,
    findInstallationId,
    mintCredential: mintInstallationCredential,
    limiter,
    logger,
  });
}
