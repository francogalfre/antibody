import { Navbar } from "@/app/(marketing)/components/navbar";
import { readSession } from "@/lib/auth/session";

import type { ReactNode } from "react";

type MarketingLayoutProperties = {
  children: ReactNode;
};

export default async function MarketingLayout({ children }: MarketingLayoutProperties) {
  const session = await readSession();

  return (
    <div className="relative">
      <Navbar isSignedIn={session !== null} />
      {children}
    </div>
  );
}
