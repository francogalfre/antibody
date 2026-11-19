import { beforeAll, describe, expect, test } from "bun:test";
import { createLocalJWKSet, exportJWK, generateKeyPair, SignJWT } from "jose";

import { ACTIONS_ISSUER, ANTIBODY_AUDIENCE } from "@/oidc/schema";
import { RejectedTokenError, verifyActionsToken } from "@/oidc/verify";

import type { CryptoKey, JWTVerifyGetKey } from "jose";

const KEY_ID = "test-key";
const REPOSITORY = "acme/shop";

type TokenOptions = {
  audience?: string;
  issuer?: string;
  workflowReference?: string;
  eventName?: string;
};

let privateKey: CryptoKey;
let keySet: JWTVerifyGetKey;

beforeAll(async () => {
  const pair = await generateKeyPair("RS256");
  const publicJwk = await exportJWK(pair.publicKey);

  privateKey = pair.privateKey;
  keySet = createLocalJWKSet({ keys: [{ ...publicJwk, kid: KEY_ID, alg: "RS256" }] });
});

async function signToken(options: TokenOptions): Promise<string> {
  return new SignJWT({
    repository: REPOSITORY,
    repository_owner: "acme",
    repository_owner_id: "42",
    job_workflow_ref:
      options.workflowReference ?? `${REPOSITORY}/.github/workflows/antibody.yml@refs/heads/main`,
    event_name: options.eventName ?? "schedule",
  })
    .setProtectedHeader({ alg: "RS256", kid: KEY_ID })
    .setIssuer(options.issuer ?? ACTIONS_ISSUER)
    .setAudience(options.audience ?? ANTIBODY_AUDIENCE)
    .setIssuedAt()
    .setExpirationTime("5m")
    .sign(privateKey);
}

describe("actions token verification", () => {
  test("a token from the antibody workflow is accepted", async () => {
    const claims = await verifyActionsToken(await signToken({}), keySet);

    expect(claims.repository).toBe(REPOSITORY);
    expect(claims.repository_owner_id).toBe(42);
  });

  test("a different audience is rejected", async () => {
    const token = await signToken({ audience: "someone-else" });

    expect(verifyActionsToken(token, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });

  test("a different issuer is rejected", async () => {
    const token = await signToken({ issuer: "https://example.com" });

    expect(verifyActionsToken(token, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });

  test("a workflow other than antibody.yml is rejected", async () => {
    const token = await signToken({
      workflowReference: `${REPOSITORY}/.github/workflows/release.yml@refs/heads/main`,
    });

    expect(verifyActionsToken(token, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });

  test("a workflow from another repository is rejected", async () => {
    const token = await signToken({
      workflowReference: "evil/shop/.github/workflows/antibody.yml@refs/heads/main",
    });

    expect(verifyActionsToken(token, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });

  test("a pull request event is rejected", async () => {
    const token = await signToken({ eventName: "pull_request" });

    expect(verifyActionsToken(token, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });

  test("a token signed by an unknown key is rejected", async () => {
    const stranger = await generateKeyPair("RS256");
    const forged = await new SignJWT({ repository: REPOSITORY })
      .setProtectedHeader({ alg: "RS256", kid: KEY_ID })
      .setIssuer(ACTIONS_ISSUER)
      .setAudience(ANTIBODY_AUDIENCE)
      .sign(stranger.privateKey);

    expect(verifyActionsToken(forged, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });
});
