"use client";

import Image from "next/image";
import Link from "next/link";

import { ArrowDown01Icon, Logout01Icon, Settings02Icon, UserCircleIcon } from "hugeicons-react";

import { Dropdown } from "@antibody/ui/dropdown/root";
import { DropdownContent } from "@antibody/ui/dropdown/content";
import { DropdownItem } from "@antibody/ui/dropdown/item";
import { DropdownSeparator } from "@antibody/ui/dropdown/separator";
import { DropdownTrigger } from "@antibody/ui/dropdown/trigger";

import { signOut } from "@/lib/auth/actions";

const AVATAR_SIZE_IN_PIXELS = 28;

type UserMenuProperties = {
  login: string;
  name: string;
};

export function UserMenu({ login, name }: UserMenuProperties) {
  return (
    <Dropdown>
      <DropdownTrigger asChild>
        <button
          type="button"
          aria-label={`Account menu for ${login}`}
          className="group inline-flex h-9 cursor-pointer items-center gap-2 rounded-full border border-line pr-2 pl-1 transition-colors duration-150 hover:border-line-strong hover:bg-surface data-[state=open]:border-line-strong data-[state=open]:bg-surface"
        >
          <Image
            src={`https://github.com/${login}.png?size=64`}
            alt=""
            width={AVATAR_SIZE_IN_PIXELS}
            height={AVATAR_SIZE_IN_PIXELS}
            unoptimized
            className="size-7 rounded-full bg-surface"
          />
          <ArrowDown01Icon
            aria-hidden="true"
            className="size-3.5 text-muted transition-transform duration-150 group-data-[state=open]:rotate-180"
          />
        </button>
      </DropdownTrigger>
      <DropdownContent>
        <div className="px-2.5 py-2">
          <p className="truncate text-[14px] font-medium text-bone-bright">{name}</p>
          <p className="truncate font-mono text-[12px] text-muted">@{login}</p>
        </div>
        <DropdownSeparator />
        <DropdownItem asChild>
          <a href={`https://github.com/${login}`} target="_blank" rel="noreferrer">
            <UserCircleIcon aria-hidden="true" />
            GitHub profile
          </a>
        </DropdownItem>
        <DropdownItem asChild>
          <Link href="/settings">
            <Settings02Icon aria-hidden="true" />
            Settings
          </Link>
        </DropdownItem>
        <DropdownSeparator />
        <DropdownItem onSelect={() => void signOut()}>
          <Logout01Icon aria-hidden="true" />
          Sign out
        </DropdownItem>
      </DropdownContent>
    </Dropdown>
  );
}
