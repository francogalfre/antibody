import { DIAGNOSIS_PERMISSIONS } from "@/github/permissions";
import { mintInstallationToken } from "@/github/token";
import { requestDiagnosis } from "@/diagnosis/request";
import { storeDiagnosis } from "@/diagnosis/store";

import type { DiagnosisOutcome } from "@/diagnosis/schema";
import type { RepositoryAccess } from "@/organization/lookup";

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
