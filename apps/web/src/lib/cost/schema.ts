export const MODEL_ROLES = ["reader", "engineer", "reviewer", "judge"] as const;

export type ModelRole = (typeof MODEL_ROLES)[number];

export type PresetName = "economy" | "balanced" | "max";

export type ModelPrices = {
  inputInDollarsPerMillionTokens: number;
  outputInDollarsPerMillionTokens: number;
};

export type TokenUsage = {
  inputTokens: number;
  outputTokens: number;
};

export type RunScenario = Record<ModelRole, TokenUsage>;

export type CostRange = {
  lowInDollars: number;
  highInDollars: number;
};

export type CostEstimate = {
  perRun: CostRange;
  perMonth: CostRange | null;
};
