import { Navigation } from "@/app/(dashboard)/components/navigation";
import { requireSession } from "@/lib/auth/session";

import type { Metadata } from "next";
import type { ReactNode } from "react";

type DashboardLayoutProperties = {
  children: ReactNode;
};

export const metadata: Metadata = {
  robots: { index: false, follow: false },
};

export default async function DashboardLayout({ children }: DashboardLayoutProperties) {
  const session = await requireSession();

  return (
    <>
      <a
        href="#content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-control focus:bg-bone-bright focus:px-3 focus:py-2 focus:text-void"
      >
        Skip to content
      </a>
      <Navigation login={session.user.githubLogin} name={session.user.name} />
      <div id="content">{children}</div>
    </>
  );
}
