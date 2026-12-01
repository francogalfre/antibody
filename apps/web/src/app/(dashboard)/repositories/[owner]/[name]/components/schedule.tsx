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

export function ScheduleForm({ owner, name, schedule }: ScheduleFormProperties) {
  const [state, action, isPending] = useActionState(submitSchedule, INITIAL_FORM_STATE);
  const [draft, setDraft] = useState(schedule);

  const cron = buildScheduleCron(draft);

  return (
    <form action={action} className="grid max-w-xl gap-4">
      <input type="hidden" name="owner" value={owner} />
      <input type="hidden" name="name" value={name} />
      <Field identifier="kind" label="How often">
        <Select
          id="kind"
          name="kind"
          value={draft.kind}
          onChange={(event) =>
            setDraft({ ...draft, kind: scheduleKindSchema.parse(event.target.value) })
          }
        >
          <option value="daily">Every day</option>
          <option value="weekly">Every week</option>
          <option value="manual">Manual only</option>
        </Select>
      </Field>
      <Field identifier="weekday" label="Weekday">
        <Select
          id="weekday"
          name="weekday"
          value={draft.weekday}
          disabled={draft.kind !== "weekly"}
          onChange={(event) => setDraft({ ...draft, weekday: Number(event.target.value) })}
        >
          {WEEKDAY_NAMES.map((weekdayName, index) => (
            <option key={weekdayName} value={index}>
              {weekdayName}
            </option>
          ))}
        </Select>
      </Field>
      {draft.kind === "weekly" ? null : (
        <input type="hidden" name="weekday" value={draft.weekday} />
      )}
      <p className="text-[13px] text-muted">
        {describeSchedule(draft)}{" "}
        {cron ? (
          <>
            Cron: <code className="font-mono text-bone">{cron}</code>
          </>
        ) : null}
      </p>
      <p className="text-[13px] text-muted">
        The cron expression is saved here. To change when the Action runs, set the same value in{" "}
        <code className="font-mono">.github/workflows/antibody.yml</code>.
      </p>
      <FormMessage state={state} />
      <div>
        <Button type="submit" isLoading={isPending}>
          {isPending ? "Saving" : "Save schedule"}
        </Button>
      </div>
    </form>
  );
}
