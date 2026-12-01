"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { mergeClassNames } from "@antibody/ui/classnames";

const LINKS = [
  { href: "/repositories", label: "Projects" },
  { href: "/settings", label: "Settings" },
] as const;

export function NavigationLinks() {
  const pathname = usePathname();

  return (
    <ul className="flex items-center gap-1">
      {LINKS.map((link) => {
        const isActive = pathname === link.href || pathname.startsWith(`${link.href}/`);

        return (
          <li key={link.href}>
            <Link
              href={link.href}
              aria-current={isActive ? "page" : undefined}
              className={mergeClassNames(
                "inline-flex h-8 items-center rounded-control px-3 text-[14px] no-underline transition-colors duration-150",
                isActive
                  ? "bg-line text-bone-bright"
                  : "text-muted hover:bg-surface hover:text-bone-bright",
              )}
            >
              {link.label}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
