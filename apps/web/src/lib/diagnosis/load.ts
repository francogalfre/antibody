import { DIAGNOSIS_PERMISSIONS } from "@/lib/github/permissions";
import { mintInstallationToken } from "@/lib/github/token";
import { requestDiagnosis } from "@/lib/diagnosis/request";
import { storeDiagnosis } from "@/lib/diagnosis/store";

import type { DiagnosisOutcome } from "@/lib/diagnosis/schema";
import type { RepositoryAccess } from "@/lib/organization/lookup";

export async function loadDiagnosis(access: RepositoryAccess): Promise<DiagnosisOutcome> {
  const { organization, repository } = access;

  const outcome = await requestDiagnosis({
    repository: `${repository.owner}/${repository.name}`,
    installationToken: await mintInstallationToken({
      installationId: repository.installationId,
      permissions: DIAGNOSIS_PERMISSIONS,
      repositoryName: repository.name,
    }),
  });

  if (outcome.kind === "ready") {
    await storeDiagnosis(
      {
        organizationId: organization.organizationId,
        owner: repository.owner,
        name: repository.name,
      },
      outcome.diagnosis,
    );
  }

  return outcome;
}
