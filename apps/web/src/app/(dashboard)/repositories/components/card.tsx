import Link from "next/link";

import { Badge } from "@antibody/ui/badge";

import { ActivationToggle } from "@/app/(dashboard)/components/activation";

import type { ProjectCard } from "@/lib/dashboard/schema";

type ProjectCardProperties = {
  project: ProjectCard;
};

export function ProjectItem({ project }: ProjectCardProperties) {
  return (
    <li className="flex flex-col justify-between gap-6 rounded-panel border border-line p-4 transition-colors duration-150 hover:border-line-strong">
      <div className="grid gap-1">
        <Link
          href={`/repositories/${project.owner}/${project.name}`}
          className="truncate font-mono text-[15px] text-bone-bright no-underline hover:underline"
        >
          <span className="text-muted">{project.owner}/</span>
          {project.name}
        </Link>
        <p className="line-clamp-2 text-[13px] text-muted">{project.toolsSummary}</p>
      </div>
      <div className="flex items-center justify-between gap-3">
        {project.auditScore === null ? (
          <Badge>No score</Badge>
        ) : (
          <Badge>
            <span className="font-mono">{project.auditScore}</span>/100
          </Badge>
        )}
        <ActivationToggle owner={project.owner} name={project.name} isActive={project.isActive} />
      </div>
    </li>
  );
}
