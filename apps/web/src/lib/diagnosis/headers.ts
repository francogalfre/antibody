type DiagnosisHeaders = {
  "Content-Type": string;
  Authorization: string;
};

export function buildDiagnosisHeaders(secret: string): DiagnosisHeaders {
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${secret}`,
  };
}
