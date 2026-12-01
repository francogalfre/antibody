"use client";

import { Alert02Icon, Refresh01Icon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";
import { Empty } from "@antibody/ui/empty";

type ErrorStateProperties = {
  title: string;
  reset: () => void;
};

export function ErrorState({ title, reset }: ErrorStateProperties) {
  return (
    <main className="mx-auto max-w-6xl px-4 py-12 md:px-8">
      <Empty
        tone="problem"
        icon={<Alert02Icon className="size-6" />}
        title={title}
        message="Something went wrong while reading your data. Nothing was changed. Try again, and if it keeps failing, check that the GitHub App is still installed."
      >
        <Button onClick={reset}>
          <Refresh01Icon className="size-4" aria-hidden="true" />
          Try again
        </Button>
      </Empty>
    </main>
  );
}
