"use client";

import { useActionState } from "react";

import { Button } from "@antibody/ui/button";
import { Input } from "@antibody/ui/input";
import { Select } from "@antibody/ui/select";

import { Field } from "@/app/(dashboard)/components/field";
import { FormMessage } from "@/app/(dashboard)/components/message";
import { Option } from "@/app/(dashboard)/components/option";
import { INITIAL_FORM_STATE } from "@/lib/forms/state";
import { submitSetup } from "@/lib/setup/actions";

const AGENT_OPTIONS = [
  { value: "claude_code", label: "Claude Code" },
  { value: "codex", label: "Codex" },
  { value: "cursor", label: "Cursor" },
  { value: "pi", label: "pi" },
  { value: "copilot", label: "Copilot" },
];

const PROVIDER_OPTIONS = [
  { value: "openrouter", label: "OpenRouter" },
  { value: "vercel_ai_gateway", label: "Vercel AI Gateway" },
];

const PRESET_OPTIONS = [
  { value: "economy", label: "Economy" },
  { value: "balanced", label: "Balanced" },
  { value: "max", label: "Max" },
];

type SetupFormProperties = {
  owner: string;
  name: string;
};

export function SetupForm({ owner, name }: SetupFormProperties) {
  const [state, action] = useActionState(submitSetup, INITIAL_FORM_STATE);

  return (
    <form action={action} className="mt-8 grid max-w-xl gap-6">
      <input type="hidden" name="owner" value={owner} />
      <input type="hidden" name="name" value={name} />
      <fieldset className="grid gap-3">
        <legend className="mb-2 text-[13px] font-medium text-muted">Agents to support</legend>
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
      <Field identifier="frequencyInDays" label="Run every (days)">
        <Input
          id="frequencyInDays"
          name="frequencyInDays"
          type="number"
          min={1}
          max={30}
          defaultValue={3}
          required
        />
      </Field>
      <Field identifier="modelProvider" label="Model provider">
        <Select id="modelProvider" name="modelProvider" defaultValue="openrouter">
          {PROVIDER_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </Select>
      </Field>
      <Field identifier="modelPreset" label="Model preset">
        <Select id="modelPreset" name="modelPreset" defaultValue="balanced">
          {PRESET_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </Select>
      </Field>
      <Field identifier="budgetInDollars" label="Budget per run (USD)">
        <Input
          id="budgetInDollars"
          name="budgetInDollars"
          type="number"
          min={0.1}
          max={100}
          step={0.1}
          defaultValue={1}
          required
        />
      </Field>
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
        <Button variant="primary" type="submit">
          Open the setup pull request
        </Button>
      </div>
    </form>
  );
}
