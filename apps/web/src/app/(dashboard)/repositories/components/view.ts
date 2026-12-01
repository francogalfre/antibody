"use client";

import { useEffect, useState } from "react";

export type ProjectView = "grid" | "list";

const STORAGE_KEY = "antibody.projects.view";

function readStoredView(): ProjectView {
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "list" ? "list" : "grid";
  } catch {
    return "grid";
  }
}

function writeStoredView(view: ProjectView): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, view);
  } catch {
    return;
  }
}

export function useProjectView(): [ProjectView, (view: ProjectView) => void] {
  const [view, setView] = useState<ProjectView>("grid");

  useEffect(() => {
    setView(readStoredView());
  }, []);

  function changeView(next: ProjectView): void {
    setView(next);
    writeStoredView(next);
  }

  return [view, changeView];
}
