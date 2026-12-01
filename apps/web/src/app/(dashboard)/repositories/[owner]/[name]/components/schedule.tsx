"use client";

import { useActionState, useState } from "react";

import { Button } from "@antibody/ui/button";
import { Select } from "@antibody/ui/select";

import { Field } from "@/app/(dashboard)/components/field";
import { FormMessage } from "@/app/(dashboard)/components/message";
import { INITIAL_FORM_STATE } from "@/lib/forms/state";
import { buildScheduleCron } from "@/lib/schedule/cron";
import { describeSchedule } from "@/lib/schedule/describe";
import { submitSchedule } from "@/lib/schedule/actions";
import { scheduleKindSchema, WEEKDAY_NAMES } from "@/lib/schedule/schema";

import type { RepositorySchedule } from "@/lib/schedule/schema";

type ScheduleFormProperties = {
  owner: string;
  name: string;
  schedule: RepositorySchedule;
};

const KIND_OPTIONS = [
  { value: "daily", label: "Every day" },
  { value: "weekly", label: "Every week" },
  { value: "manual", label: "Manual only" },
];

const WEEKDAY_OPTIONS = WEEKDAY_NAMES.map((weekdayName, index) => ({
  value: String(index),
  label: weekdayName,
}));

export function ScheduleForm({ owner, name, schedule }: ScheduleFormProperties) {
  const [state, action, isPending] = useActionState(submitSchedule, INITIAL_FORM_STATE);
  const [draft, setDraft] = useState(schedule);

  const cron = buildScheduleCron(draft);
  const isWeekly = draft.kind === "weekly";

  return (
    <form action={action} className="grid gap-5">
      <input type="hidden" name="owner" value={owner} />
      <input type="hidden" name="name" value={name} />
      {isWeekly ? null : <input type="hidden" name="weekday" value={draft.weekday} />}
      <div className="grid gap-4 sm:grid-cols-2">
        <Field identifier="kind" label="How often">
          <Select
            id="kind"
            name="kind"
            value={draft.kind}
            onValueChange={(next) => setDraft({ ...draft, kind: scheduleKindSchema.parse(next) })}
            options={KIND_OPTIONS}
          />
        </Field>
        <Field identifier="weekday" label="Weekday">
          <Select
            id="weekday"
            name={isWeekly ? "weekday" : undefined}
            value={String(draft.weekday)}
            disabled={!isWeekly}
            onValueChange={(next) => setDraft({ ...draft, weekday: Number(next) })}
            options={WEEKDAY_OPTIONS}
          />
        </Field>
      </div>
      <div className="grid gap-1 rounded-control border border-line px-4 py-3 text-[14px]">
        <p className="text-bone">{describeSchedule(draft)}</p>
        {cron ? (
          <p className="text-muted">
            Cron: <code className="font-mono text-bone">{cron}</code>
          </p>
        ) : null}
        <p className="text-[13px] text-muted">
          To change when the Action runs, set the same value in{" "}
          <code className="font-mono">.github/workflows/antibody.yml</code>.
        </p>
      </div>
      <FormMessage state={state} />
      <div>
        <Button type="submit" variant="primary" isLoading={isPending}>
          Save schedule
        </Button>
      </div>
    </form>
  );
}
