import Link from "next/link";

import { Footer } from "@/app/(marketing)/components/footer";
import { Header } from "@/components/layout/header";
import { readSession } from "@/lib/auth/session";

import type { ReactNode } from "react";

type MarketingLayoutProperties = {
  children: ReactNode;
};

export default async function MarketingLayout({ children }: MarketingLayoutProperties) {
  const session = await readSession();

  return (
    <>
      <Header>
        {session ? (
          <Link
            href="/repositories"
            className="text-[15px] text-bone no-underline hover:text-bone-bright"
          >
            Repositories
          </Link>
        ) : null}
      </Header>
      {children}
      <Footer />
    </>
  );
}
