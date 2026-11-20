import type { DiagnosisSchema } from "@antibody/contracts/diagnosis";

export type Diagnosis = DiagnosisSchema;

export type DiagnosisOutcome =
  | { kind: "ready"; diagnosis: Diagnosis }
  | { kind: "unavailable"; message: string }
  | { kind: "invalid"; message: string };

export type DiagnosisRequest = {
  repository: string;
  installationToken: string;
};
