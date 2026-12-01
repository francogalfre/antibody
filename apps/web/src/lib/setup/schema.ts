import { z } from "zod";

import { configurationSchema } from "@antibody/contracts/configuration";

import { MAXIMUM_WEEKDAY, scheduleKindSchema } from "@/lib/schedule/schema";

export const MAXIMUM_BUDGET_IN_DOLLARS = 100;
export const MINIMUM_BUDGET_IN_DOLLARS = 0.05;

const agentSchema = configurationSchema["shape"]["supported_agents"].unwrap().element;
const providerSchema = configurationSchema["shape"]["model_provider"].unwrap();
const presetSchema = configurationSchema["shape"]["model_preset"].unwrap();

export const setupFormSchema = z.object({
  owner: z.string().min(1),
  name: z.string().min(1),
  agents: z.array(agentSchema).min(1),
  scheduleKind: scheduleKindSchema,
  scheduleWeekday: z.coerce.number().int().min(0).max(MAXIMUM_WEEKDAY),
  modelProvider: providerSchema,
  modelPreset: presetSchema,
  budgetInDollars: z.coerce.number().min(MINIMUM_BUDGET_IN_DOLLARS).max(MAXIMUM_BUDGET_IN_DOLLARS),
  isTrialEnabled: z.boolean(),
  isStatisticsOptedIn: z.boolean(),
});

export type SetupChoices = z.infer<typeof setupFormSchema>;

export type SetupDeployment = {
  actionReference: string;
  apiUrl: string;
};

export type SetupFile = {
  path: string;
  content: string;
};

export type RepositoryTarget = {
  owner: string;
  repo: string;
};

export type BranchPlan = {
  parentSha: string;
  existingSha: string | null;
};

export type BranchRange = {
  baseSha: string;
  headSha: string;
};

export type CommitOwners = {
  authorLogin: string | null;
  committerLogin: string | null;
};

export type BranchComparison = {
  aheadBy: number;
  commits: CommitOwners[];
};

export type SetupPullRequestRequest = {
  botLogin: string;
  owner: string;
  name: string;
  files: SetupFile[];
  title: string;
  body: string;
};
