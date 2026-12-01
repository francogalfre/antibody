"use client";

import { useActionState, useState } from "react";

import { Button } from "@antibody/ui/button";
import { Input } from "@antibody/ui/input";
import { Select } from "@antibody/ui/select";

import { Field } from "@/app/(dashboard)/components/field";
import { FormMessage } from "@/app/(dashboard)/components/message";
import { Option } from "@/app/(dashboard)/components/option";
import { AGENT_OPTIONS } from "@/lib/agents/labels";
import { INITIAL_FORM_STATE } from "@/lib/forms/state";
import { scheduleKindSchema, WEEKDAY_NAMES } from "@/lib/schedule/schema";
import { submitSetup } from "@/lib/setup/actions";
import { MAXIMUM_BUDGET_IN_DOLLARS, MINIMUM_BUDGET_IN_DOLLARS } from "@/lib/setup/schema";

import type { RepositorySchedule } from "@/lib/schedule/schema";

const PROVIDER_OPTIONS = [
  { value: "openrouter", label: "OpenRouter" },
  { value: "vercel_ai_gateway", label: "Vercel AI Gateway" },
];

const PRESET_OPTIONS = [
  { value: "economy", label: "Economy" },
  { value: "balanced", label: "Balanced" },
  { value: "max", label: "Max" },
];

const KIND_OPTIONS = [
  { value: "daily", label: "Every day" },
  { value: "weekly", label: "Every week" },
  { value: "manual", label: "Manual only" },
];

const WEEKDAY_OPTIONS = WEEKDAY_NAMES.map((weekdayName, index) => ({
  value: String(index),
  label: weekdayName,
}));

const DEFAULT_BUDGET_IN_DOLLARS = 1;
const BUDGET_STEP_IN_DOLLARS = 0.05;

type SetupFormProperties = {
  owner: string;
  name: string;
  schedule: RepositorySchedule;
};

export function SetupForm({ owner, name, schedule }: SetupFormProperties) {
  const [state, action, isPending] = useActionState(submitSetup, INITIAL_FORM_STATE);
  const [draft, setDraft] = useState(schedule);

  const isWeekly = draft.kind === "weekly";

  return (
    <form action={action} className="mt-8 grid gap-6">
      <input type="hidden" name="owner" value={owner} />
      <input type="hidden" name="name" value={name} />
      {isWeekly ? null : <input type="hidden" name="scheduleWeekday" value={draft.weekday} />}
      <fieldset className="grid gap-3 sm:grid-cols-3">
        <legend className="mb-3 text-[13px] font-medium text-muted">
          Coding agents to support
        </legend>
        {AGENT_OPTIONS.map((option) => (
          <Option
            key={option.value}
            name="agents"
            value={option.value}
            label={option.label}
            defaultChecked={option.value === "claude_code"}
          />
        ))}
      </fieldset>
      <div className="grid gap-5 sm:grid-cols-2">
        <Field identifier="scheduleKind" label="How often it runs">
          <Select
            id="scheduleKind"
            name="scheduleKind"
            value={draft.kind}
            onValueChange={(next) => setDraft({ ...draft, kind: scheduleKindSchema.parse(next) })}
            options={KIND_OPTIONS}
          />
        </Field>
        <Field identifier="scheduleWeekday" label="Weekday">
          <Select
            id="scheduleWeekday"
            name={isWeekly ? "scheduleWeekday" : undefined}
            value={String(draft.weekday)}
            disabled={!isWeekly}
            onValueChange={(next) => setDraft({ ...draft, weekday: Number(next) })}
            options={WEEKDAY_OPTIONS}
          />
        </Field>
        <Field identifier="modelProvider" label="Model provider">
          <Select
            id="modelProvider"
            name="modelProvider"
            defaultValue="openrouter"
            options={PROVIDER_OPTIONS}
          />
        </Field>
        <Field identifier="modelPreset" label="Model preset">
          <Select
            id="modelPreset"
            name="modelPreset"
            defaultValue="economy"
            options={PRESET_OPTIONS}
          />
        </Field>
        <div className="grid gap-2 sm:col-span-2">
          <Field identifier="budgetInDollars" label="Budget per run (USD)">
            <Input
              id="budgetInDollars"
              name="budgetInDollars"
              type="number"
              min={MINIMUM_BUDGET_IN_DOLLARS}
              max={MAXIMUM_BUDGET_IN_DOLLARS}
              step={BUDGET_STEP_IN_DOLLARS}
              defaultValue={DEFAULT_BUDGET_IN_DOLLARS}
              required
            />
          </Field>
          <p className="text-[13px] text-muted">
            At least USD {MINIMUM_BUDGET_IN_DOLLARS}. A quiet run on the economy preset costs about
            USD 0.01, and a lower budget can stop a run before it finishes.
          </p>
        </div>
      </div>
      <Option
        name="isTrialEnabled"
        label="Trial"
        description="Run your own coding agent with and without each change to see whether the problem comes back."
      />
      <Option
        name="isStatisticsOptedIn"
        label="Share anonymous aggregate statistics"
        description="Counts only, published only when at least 20 repositories contribute. Never repository names or comment text."
      />
      <FormMessage state={state} />
      <div>
        <Button variant="primary" type="submit" isLoading={isPending}>
          Open the setup pull request
        </Button>
      </div>
    </form>
  );
}
