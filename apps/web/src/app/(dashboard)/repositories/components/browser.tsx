"use client";

import { useEffect, useRef, useState } from "react";

import { GridViewIcon, ListViewIcon, Search01Icon, SearchRemoveIcon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";
import { mergeClassNames } from "@antibody/ui/classnames";
import { Empty } from "@antibody/ui/empty";
import { Input } from "@antibody/ui/input";
import { Select } from "@antibody/ui/select";

import { ProjectItem } from "@/app/(dashboard)/repositories/components/card";
import { useProjectView } from "@/app/(dashboard)/repositories/components/view";
import { filterProjectCards } from "@/lib/dashboard/cards";

import type { ProjectView } from "@/app/(dashboard)/repositories/components/view";
import type { ProjectCard } from "@/lib/dashboard/schema";

type ProjectBrowserProperties = {
  projects: ProjectCard[];
  owners: string[];
};

const SEARCH_SHORTCUT = "/";
const ALL_OWNERS = "__all__";
const TYPING_TAGS = new Set(["INPUT", "TEXTAREA", "SELECT"]);

const VIEWS = [
  { value: "grid", label: "Grid view", Icon: GridViewIcon },
  { value: "list", label: "List view", Icon: ListViewIcon },
] as const;

function useSearchShortcut() {
  const reference = useRef<HTMLInputElement>(null);

  useEffect(() => {
    function handleKey(event: KeyboardEvent): void {
      const target = event.target instanceof HTMLElement ? event.target : null;
      const isTyping = target !== null && TYPING_TAGS.has(target.tagName);

      if (event.key !== SEARCH_SHORTCUT || isTyping || event.metaKey || event.ctrlKey) {
        return;
      }

      event.preventDefault();
      reference.current?.focus();
    }

    window.addEventListener("keydown", handleKey);

    return () => window.removeEventListener("keydown", handleKey);
  }, []);

  return reference;
}

function ViewToggle({
  view,
  onChange,
}: {
  view: ProjectView;
  onChange: (view: ProjectView) => void;
}) {
  return (
    <div
      role="group"
      aria-label="Layout"
      className="flex rounded-control border border-line-strong p-0.5"
    >
      {VIEWS.map(({ value, label, Icon }) => (
        <button
          key={value}
          type="button"
          aria-pressed={view === value}
          aria-label={label}
          onClick={() => onChange(value)}
          className={mergeClassNames(
            "inline-flex size-8 cursor-pointer items-center justify-center rounded-[6px] motion-colors",
            view === value ? "bg-line text-bone-bright" : "text-muted hover:text-bone-bright",
          )}
        >
          <Icon aria-hidden="true" className="size-4" />
        </button>
      ))}
    </div>
  );
}

export function ProjectBrowser({ projects, owners }: ProjectBrowserProperties) {
  const [search, setSearch] = useState("");
  const [owner, setOwner] = useState("");
  const [view, changeView] = useProjectView();
  const searchReference = useSearchShortcut();

  const visible = filterProjectCards(projects, search, owner);

  function clearFilters(): void {
    setSearch("");
    setOwner("");
  }

  return (
    <section id="repositories" aria-label="Repositories" className="mt-8 scroll-mt-20">
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search01Icon
            aria-hidden="true"
            className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted"
          />
          <Input
            ref={searchReference}
            type="search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            onKeyDown={(event) => (event.key === "Escape" ? event.currentTarget.blur() : undefined)}
            placeholder="Search repositories"
            aria-label="Search repositories"
            aria-keyshortcuts={SEARCH_SHORTCUT}
            className="pr-10 pl-9 [&::-webkit-search-cancel-button]:hidden"
          />
          <kbd
            aria-hidden="true"
            className="pointer-events-none absolute top-1/2 right-3 hidden size-5 -translate-y-1/2 items-center justify-center rounded-[4px] border border-line-strong font-mono text-[11px] text-muted sm:flex"
          >
            {SEARCH_SHORTCUT}
          </kbd>
        </div>
        <Select
          value={owner === "" ? ALL_OWNERS : owner}
          onValueChange={(next) => setOwner(next === ALL_OWNERS ? "" : next)}
          aria-label="Filter by owner"
          className="sm:w-52"
          options={[
            { value: ALL_OWNERS, label: "All owners" },
            ...owners.map((candidate) => ({ value: candidate, label: candidate })),
          ]}
        />
        <ViewToggle view={view} onChange={changeView} />
      </div>
      <p className="sr-only" role="status">
        {visible.length} repositories shown
      </p>
      {visible.length === 0 ? (
        <div className="mt-6">
          <Empty
            icon={<SearchRemoveIcon className="size-6" />}
            title="No repository matches"
            message="Nothing matches this search and owner. Clear the filters to see every repository again."
          >
            <Button onClick={clearFilters}>Clear filters</Button>
          </Empty>
        </div>
      ) : (
        <ul
          className={mergeClassNames(
            "mt-6 grid gap-3",
            view === "grid" ? "sm:grid-cols-2 lg:grid-cols-3" : "grid-cols-1",
          )}
        >
          {visible.map((project) => (
            <ProjectItem key={`${project.owner}/${project.name}`} project={project} view={view} />
          ))}
        </ul>
      )}
    </section>
  );
}
