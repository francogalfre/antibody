import { pgEnum } from "drizzle-orm/pg-core";

import { configurationSchema } from "@antibody/contracts/configuration";
import { patchSchema } from "@antibody/contracts/patch";
import { reportSchema } from "@antibody/contracts/report";

export const MEMBERSHIP_ROLES = ["owner", "member"] as const;
export const RUN_STATUSES = ["running", "succeeded", "failed"] as const;
export const PROBLEM_STATUSES = ["active", "resolved"] as const;
export const PULL_REQUEST_STATES = ["open", "merged", "closed"] as const;
export const SCHEDULE_KINDS = ["daily", "weekly", "manual"] as const;

export const RUN_MODES = patchSchema["shape"]["mode"].enum;
export const RUNGS = patchSchema["shape"]["rung"].enum;
export const RISK_TIERS = patchSchema["shape"]["risk_tier"].enum;
export const MODEL_PRESETS = configurationSchema["shape"]["model_preset"].unwrap().enum;
export const MODEL_PROVIDERS = configurationSchema["shape"]["model_provider"].unwrap().enum;
export const SUPPORTED_AGENTS =
  configurationSchema["shape"]["supported_agents"].unwrap().element.enum;
export const EFFECTS =
  reportSchema["shape"]["measurements"].unwrap().element["shape"]["effect"].enum;

export const membershipRole = pgEnum("membership_role", MEMBERSHIP_ROLES);
export const runStatus = pgEnum("run_status", RUN_STATUSES);
export const runMode = pgEnum("run_mode", RUN_MODES);
export const problemStatus = pgEnum("problem_status", PROBLEM_STATUSES);
export const pullRequestState = pgEnum("pull_request_state", PULL_REQUEST_STATES);
export const scheduleKind = pgEnum("schedule_kind", SCHEDULE_KINDS);
export const effect = pgEnum("effect", EFFECTS);
export const rung = pgEnum("rung", RUNGS);
export const riskTier = pgEnum("risk_tier", RISK_TIERS);
export const modelPreset = pgEnum("model_preset", MODEL_PRESETS);
export const modelProvider = pgEnum("model_provider", MODEL_PROVIDERS);
export const supportedAgent = pgEnum("supported_agent", SUPPORTED_AGENTS);
