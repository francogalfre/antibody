import { NavigationLinks } from "@/app/(dashboard)/components/links";
import { UserMenu } from "@/app/(dashboard)/components/usermenu";
import { Logo } from "@/components/layout/logo";

type NavigationProperties = {
  login: string;
  name: string;
};

export function Navigation({ login, name }: NavigationProperties) {
  return (
    <header className="sticky top-0 z-40 border-b border-line bg-void">
      <nav
        aria-label="Main"
        className="mx-auto flex h-16 w-full max-w-6xl items-center justify-between gap-4 px-4 pt-1 md:px-8"
      >
        <div className="flex items-center gap-6">
          <Logo />
          <NavigationLinks />
        </div>
        <UserMenu login={login} name={name} />
      </nav>
    </header>
  );
}
