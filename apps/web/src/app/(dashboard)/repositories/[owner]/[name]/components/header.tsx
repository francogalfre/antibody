import Image from "next/image";
import Link from "next/link";

import { ArrowUpRight01Icon, Github01Icon, PlusSignIcon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";

import { ActivationToggle } from "@/app/(dashboard)/components/activation";

type RepositoryHeaderProperties = {
  owner: string;
  name: string;
  defaultBranch: string;
  isActive: boolean;
  isAdded: boolean;
};

const AVATAR_SIZE_IN_PIXELS = 48;

export function RepositoryHeader({
  owner,
  name,
  defaultBranch,
  isActive,
  isAdded,
}: RepositoryHeaderProperties) {
  return (
    <header>
      <nav aria-label="Breadcrumb" className="text-[13px] text-muted">
        <Link href="/repositories" className="no-underline hover:text-bone-bright">
          Projects
        </Link>
        <span aria-hidden="true"> / </span>
        <span aria-current="page">{name}</span>
      </nav>
      <div className="mt-4 flex flex-wrap items-center justify-between gap-4">
        <div className="flex min-w-0 items-center gap-4">
          <Image
            src={`https://github.com/${owner}.png?size=96`}
            alt=""
            width={AVATAR_SIZE_IN_PIXELS}
            height={AVATAR_SIZE_IN_PIXELS}
            unoptimized
            className="size-12 shrink-0 rounded-panel bg-surface"
          />
          <div className="min-w-0">
            <h1 className="truncate font-mono text-[24px] font-medium tracking-[-0.01em] text-bone-bright">
              <span className="text-muted">{owner}/</span>
              {name}
            </h1>
            <a
              href={`https://github.com/${owner}/${name}`}
              aria-label={`Open ${owner}/${name} on GitHub, branch ${defaultBranch}`}
              className="mt-2 inline-flex h-[30px] items-center gap-1.5 rounded-control border border-line-strong px-2.5 font-mono text-[13px] text-bone no-underline motion-colors hover:border-bone hover:bg-surface hover:text-bone-bright"
            >
              <Github01Icon aria-hidden="true" className="size-4" />
              {defaultBranch}
              <ArrowUpRight01Icon aria-hidden="true" className="size-4 text-muted" />
            </a>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {isAdded ? (
            <>
              <ActivationToggle owner={owner} name={name} isActive={isActive} />
              <Button asChild>
                <Link href={`/repositories/${owner}/${name}/diagnosis`}>Diagnosis</Link>
              </Button>
            </>
          ) : (
            <>
              <Button asChild>
                <Link href={`/repositories/${owner}/${name}/diagnosis`}>Diagnosis</Link>
              </Button>
              <Button variant="primary" asChild>
                <Link href={`/repositories/${owner}/${name}/setup`}>
                  <PlusSignIcon aria-hidden="true" className="size-4" />
                  Add Antibody
                </Link>
              </Button>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
