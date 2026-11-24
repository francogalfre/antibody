export const LISTING_PERMISSIONS = {
  metadata: "read",
} as const;

export const DIAGNOSIS_PERMISSIONS = {
  contents: "read",
  pull_requests: "read",
  checks: "read",
  metadata: "read",
} as const;

export const PUBLISH_PERMISSIONS = {
  contents: "write",
  pull_requests: "write",
} as const;

export const SETUP_PERMISSIONS = {
  contents: "write",
  pull_requests: "write",
  workflows: "write",
  metadata: "read",
} as const;
