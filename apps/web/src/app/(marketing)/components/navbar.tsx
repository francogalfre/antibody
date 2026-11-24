import Link from "next/link";

import { Logo } from "@/components/layout/logo";
import { signInWithGitHub } from "@/lib/auth/actions";

type NavbarProperties = {
  isSignedIn: boolean;
};

type NavbarLink = {
  label: string;
  href: string;
};

const NAVBAR_LINKS: NavbarLink[] = [
  { label: "How it works", href: "#how" },
  { label: "Features", href: "#features" },
  { label: "GitHub", href: "https://github.com/francogalfre/antibody" },
];

const REPOSITORIES_PATH = "/repositories";
const ACCOUNT_LINK_CLASS_NAME =
  "ml-auto text-[14px] font-medium text-bone-bright no-underline transition-opacity duration-200 hover:opacity-70";

export function Navbar({ isSignedIn }: NavbarProperties) {
  return (
    <header className="absolute inset-x-0 top-0 z-30 animate-focus [animation-delay:200ms]">
      <nav className="mx-auto flex h-20 w-full max-w-7xl items-center gap-10 px-6 md:px-12 lg:px-20">
        <Logo />
        <ul className="hidden items-center gap-8 md:flex">
          {NAVBAR_LINKS.map((link) => (
            <li key={link.href}>
              <Link
                href={link.href}
                className="text-[14px] text-bone-bright/80 no-underline transition-colors duration-200 hover:text-bone-bright"
              >
                {link.label}
              </Link>
            </li>
          ))}
        </ul>
        {isSignedIn ? (
          <Link href={REPOSITORIES_PATH} className={ACCOUNT_LINK_CLASS_NAME}>
            Repositories
          </Link>
        ) : (
          <form action={signInWithGitHub} className="ml-auto">
            <button type="submit" className={`${ACCOUNT_LINK_CLASS_NAME} cursor-pointer`}>
              Sign in
            </button>
          </form>
        )}
      </nav>
    </header>
  );
}
