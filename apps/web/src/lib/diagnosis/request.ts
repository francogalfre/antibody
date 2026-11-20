import { buildDiagnosisHeaders } from "@/lib/diagnosis/headers";
import { parseDiagnosisResponse, UNAVAILABLE_MESSAGE } from "@/lib/diagnosis/parse";
import { readEnvironment } from "@/lib/environment/read";

import type { DiagnosisOutcome, DiagnosisRequest } from "@/lib/diagnosis/schema";

const TIMEOUT_IN_SECONDS = 90;
const MILLISECONDS_PER_SECOND = 1000;

export async function requestDiagnosis(request: DiagnosisRequest): Promise<DiagnosisOutcome> {
  const environment = readEnvironment();

  try {
    const response = await fetch(environment.ANTIBODY_DIAGNOSIS_URL, {
      method: "POST",
      headers: buildDiagnosisHeaders(environment.ANTIBODY_DIAGNOSIS_SECRET),
      body: JSON.stringify(request),
      signal: AbortSignal.timeout(TIMEOUT_IN_SECONDS * MILLISECONDS_PER_SECOND),
      cache: "no-store",
    });

    if (!response.ok) {
      return { kind: "unavailable", message: UNAVAILABLE_MESSAGE };
    }

    return parseDiagnosisResponse(await response.text());
  } catch {
    return { kind: "unavailable", message: UNAVAILABLE_MESSAGE };
  }
}
