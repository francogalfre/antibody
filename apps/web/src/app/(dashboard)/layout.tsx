import { Navigation } from "@/app/(dashboard)/components/navigation";
import { Header } from "@/components/layout/header";
import { requireSession } from "@/lib/auth/session";

import type { ReactNode } from "react";

type DashboardLayoutProperties = {
  children: ReactNode;
};

export default async function DashboardLayout({ children }: DashboardLayoutProperties) {
  await requireSession();

  return (
    <>
      <Header>
        <Navigation />
      </Header>
      {children}
    </>
  );
}
