"use client";

import { ErrorState } from "@/app/(dashboard)/components/error";

type DashboardErrorProperties = {
  reset: () => void;
};

export default function DashboardError({ reset }: DashboardErrorProperties) {
  return <ErrorState title="This page did not load" reset={reset} />;
}
