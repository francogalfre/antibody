import { Tabs } from "@antibody/ui/tabs/root";
import { TabsContent } from "@antibody/ui/tabs/content";
import { TabsList } from "@antibody/ui/tabs/list";
import { TabsTrigger } from "@antibody/ui/tabs/trigger";

import { Problems } from "@/app/(dashboard)/repositories/[owner]/[name]/components/problems";
import { PullRequests } from "@/app/(dashboard)/repositories/[owner]/[name]/components/pullrequests";
import { Runs } from "@/app/(dashboard)/repositories/[owner]/[name]/components/runs";
import { RepositorySettings } from "@/app/(dashboard)/repositories/[owner]/[name]/components/settings";

import type { DashboardData } from "@/lib/dashboard/schema";
import type { StoredKeySummary } from "@/lib/keys/schema";
import type { RunDetail } from "@/lib/runs/schema";
import type { RepositorySchedule } from "@/lib/schedule/schema";

type SectionsProperties = {
  dashboard: DashboardData | null;
  owner: string;
  name: string;
  repositoryUrl: string;
  runDetails: RunDetail[];
  schedule: RepositorySchedule;
  storedKeys: StoredKeySummary[];
  initialTab: "runs" | "settings";
};

export function Sections({
  dashboard,
  owner,
  name,
  repositoryUrl,
  runDetails,
  schedule,
  storedKeys,
  initialTab,
}: SectionsProperties) {
  return (
    <Tabs defaultValue={initialTab} className="mt-12">
      <TabsList className="overflow-x-auto overflow-y-hidden [scrollbar-width:none] sm:overflow-visible [&::-webkit-scrollbar]:hidden">
        <TabsTrigger value="runs">Runs</TabsTrigger>
        <TabsTrigger value="problems">Problems</TabsTrigger>
        <TabsTrigger value="pullrequests">Pull requests</TabsTrigger>
        <TabsTrigger value="settings">Settings</TabsTrigger>
      </TabsList>
      <TabsContent value="runs">
        <Runs runs={runDetails} repositoryUrl={repositoryUrl} />
      </TabsContent>
      <TabsContent value="problems">
        <Problems problems={dashboard?.problems ?? []} evidence={dashboard?.evidence ?? []} />
      </TabsContent>
      <TabsContent value="pullrequests">
        <PullRequests pullRequests={dashboard?.pullRequests ?? []} />
      </TabsContent>
      <TabsContent value="settings">
        <RepositorySettings owner={owner} name={name} schedule={schedule} storedKeys={storedKeys} />
      </TabsContent>
    </Tabs>
  );
}
