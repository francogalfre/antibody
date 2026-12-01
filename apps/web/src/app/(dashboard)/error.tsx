"use client";

import { Button } from "@antibody/ui/button";

type DashboardErrorProperties = {
  reset: () => void;
};

export default function DashboardError({ reset }: DashboardErrorProperties) {
  return (
    <main className="mx-auto max-w-5xl px-4 py-12 md:px-8">
      <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">
        This page did not load
      </h1>
      <p role="alert" className="mt-4 text-infection-text">
        Something went wrong while reading your data. Nothing was changed.
      </p>
      <div className="mt-6">
        <Button onClick={reset}>Try again</Button>
      </div>
    </main>
  );
}
