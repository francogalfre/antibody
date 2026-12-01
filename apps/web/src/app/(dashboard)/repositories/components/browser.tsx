"use client";

import { useState } from "react";

import { Empty } from "@antibody/ui/empty";
import { Input } from "@antibody/ui/input";
import { Select } from "@antibody/ui/select";

import { ProjectItem } from "@/app/(dashboard)/repositories/components/card";
import { filterProjectCards } from "@/lib/dashboard/cards";

import type { ProjectCard } from "@/lib/dashboard/schema";

type ProjectBrowserProperties = {
  projects: ProjectCard[];
  owners: string[];
};

export function ProjectBrowser({ projects, owners }: ProjectBrowserProperties) {
  const [search, setSearch] = useState("");
  const [owner, setOwner] = useState("");

  const visible = filterProjectCards(projects, search, owner);

  return (
    <section className="mt-8">
      <div className="flex flex-col gap-3 sm:flex-row">
        <Input
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search repositories"
          aria-label="Search repositories"
        />
        <Select
          value={owner}
          onChange={(event) => setOwner(event.target.value)}
          aria-label="Filter by owner"
          className="sm:w-56"
        >
          <option value="">All owners</option>
          {owners.map((candidate) => (
            <option key={candidate} value={candidate}>
              {candidate}
            </option>
          ))}
        </Select>
      </div>
      {visible.length === 0 ? (
        <Empty message="No repository matches. Clear the search or pick another owner." />
      ) : (
        <ul className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {visible.map((project) => (
            <ProjectItem key={`${project.owner}/${project.name}`} project={project} />
          ))}
        </ul>
      )}
    </section>
  );
}
