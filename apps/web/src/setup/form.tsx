"use client";

import { useActionState } from "react";

import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { FormMessage } from "@/forms/message";
import { INITIAL_FORM_STATE } from "@/forms/state";
import { submitSetup } from "@/setup/actions";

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
          <Checkbox
            key={option.value}
            name="agents"
            value={option.value}
            label={option.label}
            defaultChecked={option.value === "claude_code"}
          />
        ))}
      </fieldset>
      <label className="grid gap-2">
        <span className="text-[13px] font-medium text-muted">Run every (days)</span>
        <Input name="frequencyInDays" type="number" min={1} max={30} defaultValue={3} required />
      </label>
      <label className="grid gap-2">
        <span className="text-[13px] font-medium text-muted">Model provider</span>
        <Select name="modelProvider" defaultValue="openrouter">
          {PROVIDER_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </Select>
      </label>
      <label className="grid gap-2">
        <span className="text-[13px] font-medium text-muted">Model preset</span>
        <Select name="modelPreset" defaultValue="balanced">
          {PRESET_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </Select>
      </label>
      <label className="grid gap-2">
        <span className="text-[13px] font-medium text-muted">Budget per run (USD)</span>
        <Input
          name="budgetInDollars"
          type="number"
          min={0.1}
          max={100}
          step={0.1}
          defaultValue={1}
          required
        />
      </label>
      <Checkbox
        name="isTrialEnabled"
        label="Trial"
        description="Run your own coding agent with and without each change to see whether the problem comes back."
      />
      <Checkbox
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
