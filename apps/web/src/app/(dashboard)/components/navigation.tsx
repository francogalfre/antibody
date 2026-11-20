import Link from "next/link";

import { Button } from "@antibody/ui/button";

import { signOut } from "@/lib/auth/actions";

export function Navigation() {
  return (
    <nav className="flex items-center gap-6 text-[15px]">
      <Link href="/repositories" className="text-bone no-underline hover:text-bone-bright">
        Repositories
      </Link>
      <Link href="/settings" className="text-bone no-underline hover:text-bone-bright">
        Settings
      </Link>
      <form action={signOut}>
        <Button type="submit" variant="ghost" className="h-auto px-0">
          Sign out
        </Button>
      </form>
    </nav>
  );
}
