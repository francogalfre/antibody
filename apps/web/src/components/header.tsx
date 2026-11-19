import Link from "next/link";

import { signOut } from "@/authentication/actions";
import { readSession } from "@/authentication/session";
import { Logo } from "@/components/logo";

export async function Header() {
  const session = await readSession();

  return (
    <header className="mx-auto flex w-full max-w-5xl items-center justify-between px-4 py-4 md:px-8">
      <Logo />
      {session ? (
        <nav className="flex items-center gap-6 text-[15px]">
          <Link href="/repositories" className="text-bone no-underline hover:text-bone-bright">
            Repositories
          </Link>
          <Link href="/settings" className="text-bone no-underline hover:text-bone-bright">
            Settings
          </Link>
          <form action={signOut}>
            <button type="submit" className="cursor-pointer text-muted hover:text-bone-bright">
              Sign out
            </button>
          </form>
        </nav>
      ) : null}
    </header>
  );
}
