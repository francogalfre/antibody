import Image from "next/image";
import Link from "next/link";

import { GitBranchIcon, GitPullRequestIcon } from "hugeicons-react";

import { Badge } from "@antibody/ui/badge";
import { Button } from "@antibody/ui/button";
import { mergeClassNames } from "@antibody/ui/classnames";

import { ActivationToggle } from "@/app/(dashboard)/components/activation";
import { pickCardTone } from "@/lib/dashboard/cards";
import { ScoreBar } from "@/app/(dashboard)/repositories/components/score";
import { RunStatus } from "@/app/(dashboard)/repositories/components/runstatus";

import type { ProjectView } from "@/app/(dashboard)/repositories/components/view";
import type { ProjectCard } from "@/lib/dashboard/schema";

type ProjectCardProperties = {
  project: ProjectCard;
  view: ProjectView;
};

const AVATAR_SIZE_IN_PIXELS = 40;

const TONE_CLASSES = {
  problem:
    "before:bg-infection hover:shadow-[0_8px_32px_-16px_rgba(215,38,30,0.35)] focus-within:shadow-[0_8px_32px_-16px_rgba(215,38,30,0.35)]",
  immune:
    "before:bg-immune hover:shadow-[0_8px_32px_-16px_rgba(110,135,168,0.35)] focus-within:shadow-[0_8px_32px_-16px_rgba(110,135,168,0.35)]",
  neutral: "before:bg-line-strong",
};
const TOOLS_SHOWN = 3;

function ProjectTools({ tools }: { tools: string[] }) {
  if (tools.length === 0) {
    return null;
  }

  return (
    <ul className="flex flex-wrap gap-1.5" aria-label="Detected tools">
      {tools.slice(0, TOOLS_SHOWN).map((tool) => (
        <li key={tool}>
          <Badge className="px-2 py-0 text-[11px] capitalize">{tool}</Badge>
        </li>
      ))}
      {tools.length > TOOLS_SHOWN ? (
        <li>
          <Badge className="px-2 py-0 text-[11px]">+{tools.length - TOOLS_SHOWN}</Badge>
        </li>
      ) : null}
    </ul>
  );
}

export function ProjectItem({ project, view }: ProjectCardProperties) {
  const isList = view === "list";
  const tone = pickCardTone(project);

  return (
    <li
      className={mergeClassNames(
        "group relative gap-4 rounded-panel before:absolute before:inset-x-4 before:top-0 before:h-px before:content-[''] border border-line p-4 motion-lift hover:-translate-y-px hover:border-line-strong hover:bg-surface focus-within:border-line-strong",
        TONE_CLASSES[tone],
        isList
          ? "grid items-center md:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)_minmax(0,1fr)_auto]"
          : "flex flex-col justify-between",
      )}
    >
      <div className="flex min-w-0 items-center gap-3">
        <Image
          src={`https://github.com/${project.owner}.png?size=80`}
          alt=""
          width={AVATAR_SIZE_IN_PIXELS}
          height={AVATAR_SIZE_IN_PIXELS}
          unoptimized
          className="size-10 shrink-0 rounded-control bg-surface"
        />
        <div className="min-w-0">
          <Link
            href={`/repositories/${project.owner}/${project.name}`}
            className="block truncate font-mono text-[14px] text-bone-bright no-underline after:absolute after:inset-0 after:rounded-panel"
          >
            <span className="text-muted">{project.owner}/</span>
            {project.name}
          </Link>
          <p className="flex items-center gap-1 font-mono text-[12px] text-muted">
            <GitBranchIcon aria-hidden="true" className="size-3.5" />
            {project.defaultBranch}
          </p>
        </div>
      </div>
      <div className="grid min-w-0 gap-2.5">
        <ProjectTools tools={project.tools} />
        <ScoreBar score={project.auditScore} />
      </div>
      <div className="grid gap-1.5">
        <RunStatus status={project.lastRunStatus} at={project.lastRunAt} />
        <p className="inline-flex items-center gap-1.5 text-[12px] text-muted">
          <GitPullRequestIcon aria-hidden="true" className="size-3.5" />
          <span className="font-mono text-bone">{project.openPullRequestCount}</span> open of{" "}
          <span className="font-mono text-bone">{project.pullRequestCount}</span>
        </p>
      </div>
      <div className="relative z-10 flex items-center justify-end gap-3">
        {project.isAdded ? (
          <ActivationToggle owner={project.owner} name={project.name} isActive={project.isActive} />
        ) : (
          <>
            <span className="text-[13px] text-muted">Not added</span>
            <Button size="small" asChild>
              <Link href={`/repositories/${project.owner}/${project.name}/setup`}>
                Add Antibody
              </Link>
            </Button>
          </>
        )}
      </div>
    </li>
  );
}
