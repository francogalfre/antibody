import { Tabs } from "@antibody/ui/tabs/root";
import { TabsContent } from "@antibody/ui/tabs/content";
import { TabsList } from "@antibody/ui/tabs/list";
import { TabsTrigger } from "@antibody/ui/tabs/trigger";

import { Problems } from "@/app/(dashboard)/repositories/[owner]/[name]/components/problems";
import { PullRequests } from "@/app/(dashboard)/repositories/[owner]/[name]/components/pullrequests";
import { Runs } from "@/app/(dashboard)/repositories/[owner]/[name]/components/runs";

import type { DashboardData } from "@/lib/dashboard/schema";

type SectionsProperties = {
  dashboard: DashboardData | null;
  repositoryUrl: string;
};

export function Sections({ dashboard, repositoryUrl }: SectionsProperties) {
  return (
    <Tabs defaultValue="problems" className="mt-12">
      <TabsList>
        <TabsTrigger value="problems">Problems</TabsTrigger>
        <TabsTrigger value="pullrequests">Pull requests</TabsTrigger>
        <TabsTrigger value="runs">Runs</TabsTrigger>
      </TabsList>
      <TabsContent value="problems">
        <Problems problems={dashboard?.problems ?? []} evidence={dashboard?.evidence ?? []} />
      </TabsContent>
      <TabsContent value="pullrequests">
        <PullRequests pullRequests={dashboard?.pullRequests ?? []} />
      </TabsContent>
      <TabsContent value="runs">
        <Runs runs={dashboard?.runs ?? []} repositoryUrl={repositoryUrl} />
      </TabsContent>
    </Tabs>
  );
}
