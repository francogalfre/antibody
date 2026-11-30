import { z } from "zod";

export const MINIMUM_FEEDBACK_LENGTH = 10;
export const MAXIMUM_FEEDBACK_LENGTH = 2000;

export const feedbackFormSchema = z.object({
  owner: z.string().min(1),
  name: z.string().min(1),
  runId: z.uuid(),
  message: z.string().trim().min(MINIMUM_FEEDBACK_LENGTH).max(MAXIMUM_FEEDBACK_LENGTH),
});

export type PullRequestRunOption = {
  runId: string;
  pullRequestNumber: number;
  pullRequestUrl: string;
  startedAt: Date;
};

export const feedbackSearchSchema = z.object({
  repository: z.string().catch(""),
  saved: z.string().catch(""),
});
