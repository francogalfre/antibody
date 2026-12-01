import { CostEstimate } from "@/app/(dashboard)/repositories/[owner]/[name]/components/cost";
import { ScheduleForm } from "@/app/(dashboard)/repositories/[owner]/[name]/components/schedule";
import { Keys } from "@/app/(dashboard)/settings/components/keys";

import type { RepositorySchedule } from "@/lib/schedule/schema";
import type { StoredKeySummary } from "@/lib/keys/schema";

type RepositorySettingsProperties = {
  owner: string;
  name: string;
  schedule: RepositorySchedule;
  storedKeys: StoredKeySummary[];
};

const SECTION_TITLE = "text-lg font-semibold tracking-tight text-bone-bright";

export function RepositorySettings({
  owner,
  name,
  schedule,
  storedKeys,
}: RepositorySettingsProperties) {
  return (
    <div className="mx-auto grid w-full max-w-3xl gap-10 pt-8">
      <section aria-labelledby="key-title">
        <h2 id="key-title" className={SECTION_TITLE}>
          Model key
        </h2>
        <p className="mt-1 text-[13px] text-muted">
          The key is shared by every repository of {owner}. Saving a key replaces the one for that
          provider. Antibody never shows it back.
        </p>
        <Keys owner={owner} storedKeys={storedKeys} />
      </section>
      <section aria-labelledby="schedule-title">
        <h2 id="schedule-title" className={SECTION_TITLE}>
          Schedule
        </h2>
        <div className="mt-4">
          <ScheduleForm owner={owner} name={name} schedule={schedule} />
        </div>
      </section>
      <section aria-labelledby="cost-title">
        <h2 id="cost-title" className={SECTION_TITLE}>
          Estimated cost
        </h2>
        <div className="mt-4">
          <CostEstimate scheduleKind={schedule.kind} />
        </div>
      </section>
    </div>
  );
}
