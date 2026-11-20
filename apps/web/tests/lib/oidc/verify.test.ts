import { beforeAll, describe, expect, test } from "bun:test";
import { createLocalJWKSet, exportJWK, generateKeyPair, SignJWT } from "jose";

import { ACTIONS_ISSUER, ANTIBODY_AUDIENCE } from "@/lib/oidc/schema";
import { RejectedTokenError, verifyActionsToken } from "@/lib/oidc/verify";

import type { CryptoKey, JWTVerifyGetKey } from "jose";

const KEY_ID = "test-key";
const OTHER_KEY_ID = "other-key";
const REPOSITORY = "acme/shop";

type TokenOptions = {
  audience?: string;
  issuer?: string;
  workflowReference?: string;
  eventName?: string;
  runnerEnvironment?: string;
  repositoryId?: string;
  algorithm?: "RS256" | "RS384";
};

let privateKey: CryptoKey;
let otherAlgorithmKey: CryptoKey;
let keySet: JWTVerifyGetKey;

beforeAll(async () => {
  const pair = await generateKeyPair("RS256");
  const publicJwk = await exportJWK(pair.publicKey);

  const otherPair = await generateKeyPair("RS384");
  const otherPublicJwk = await exportJWK(otherPair.publicKey);

  privateKey = pair.privateKey;
  otherAlgorithmKey = otherPair.privateKey;
  keySet = createLocalJWKSet({
    keys: [
      { ...publicJwk, kid: KEY_ID, alg: "RS256" },
      { ...otherPublicJwk, kid: OTHER_KEY_ID, alg: "RS384" },
    ],
  });
});

async function signToken(options: TokenOptions): Promise<string> {
  return new SignJWT({
    repository: REPOSITORY,
    repository_id: options.repositoryId ?? "7",
    repository_owner: "acme",
    repository_owner_id: "42",
    job_workflow_ref:
      options.workflowReference ?? `${REPOSITORY}/.github/workflows/antibody.yml@refs/heads/main`,
    event_name: options.eventName ?? "schedule",
    runner_environment: options.runnerEnvironment ?? "github-hosted",
  })
    .setProtectedHeader(
      options.algorithm === "RS384"
        ? { alg: "RS384", kid: OTHER_KEY_ID }
        : { alg: "RS256", kid: KEY_ID },
    )
    .setIssuer(options.issuer ?? ACTIONS_ISSUER)
    .setAudience(options.audience ?? ANTIBODY_AUDIENCE)
    .setIssuedAt()
    .setExpirationTime("5m")
    .sign(options.algorithm === "RS384" ? otherAlgorithmKey : privateKey);
}

describe("actions token verification", () => {
  test("a token from the antibody workflow is accepted", async () => {
    const claims = await verifyActionsToken(await signToken({}), keySet);

    expect(claims.repository).toBe(REPOSITORY);
    expect(claims.repository_owner_id).toBe(42);
    expect(claims.repository_id).toBe(7);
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

  test("a token signed with another algorithm is rejected", async () => {
    const token = await signToken({ algorithm: "RS384" });

    expect(verifyActionsToken(token, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });

  test("a self-hosted runner is rejected", async () => {
    const token = await signToken({ runnerEnvironment: "self-hosted" });

    expect(verifyActionsToken(token, keySet)).rejects.toBeInstanceOf(RejectedTokenError);
  });

  test("a token without a numeric repository id is rejected", async () => {
    const token = await signToken({ repositoryId: "not-a-number" });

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
