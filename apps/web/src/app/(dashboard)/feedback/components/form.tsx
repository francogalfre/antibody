"use client";

import { useActionState } from "react";

import { Button } from "@antibody/ui/button";
import { Select } from "@antibody/ui/select";
import { Textarea } from "@antibody/ui/textarea";

import { Field } from "@/app/(dashboard)/components/field";
import { FormMessage } from "@/app/(dashboard)/components/message";
import { MAXIMUM_FEEDBACK_LENGTH, MINIMUM_FEEDBACK_LENGTH } from "@/lib/feedback/schema";
import { submitFeedback } from "@/lib/feedback/actions";
import { INITIAL_FORM_STATE } from "@/lib/forms/state";

import type { PullRequestRunOption } from "@/lib/feedback/schema";

type FeedbackFormProperties = {
  owner: string;
  name: string;
  runs: PullRequestRunOption[];
};

export function FeedbackForm({ owner, name, runs }: FeedbackFormProperties) {
  const [state, action, isPending] = useActionState(submitFeedback, INITIAL_FORM_STATE);

  return (
    <form action={action} className="grid gap-4">
      <input type="hidden" name="owner" value={owner} />
      <input type="hidden" name="name" value={name} />
      <Field identifier="runId" label="Pull request">
        <Select
          id="runId"
          name="runId"
          required
          defaultValue={runs[0]?.runId}
          options={runs.map((run) => ({
            value: run.runId,
            label: `#${run.pullRequestNumber} · ${run.startedAt.toISOString().slice(0, 10)}`,
          }))}
        />
      </Field>
      <Field identifier="message" label="What do you think of this pull request?">
        <Textarea
          id="message"
          name="message"
          required
          minLength={MINIMUM_FEEDBACK_LENGTH}
          maxLength={MAXIMUM_FEEDBACK_LENGTH}
          rows={6}
        />
      </Field>
      <FormMessage state={state} />
      <div>
        <Button type="submit" variant="primary" isLoading={isPending}>
          Send feedback
        </Button>
      </div>
    </form>
  );
}
