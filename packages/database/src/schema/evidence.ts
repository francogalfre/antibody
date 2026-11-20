import { pgTable, text, unique, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { problems } from "@antibody/database/schema/problems";
import { organizationReference } from "@antibody/database/schema/tenant";

export const problemEvidence = pgTable(
  "problem_evidence",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    problemId: uuid("problem_id")
      .notNull()
      .references(() => problems.id, { onDelete: "cascade" }),
    githubCommentId: text("github_comment_id").notNull(),
    commentUrl: text("comment_url").notNull(),
    createdAt: createdAt(),
  },
  (table) => [
    unique("problem_evidence_problem_comment_unique").on(table.problemId, table.githubCommentId),
    isolateByOrganization("problem_evidence", table.organizationId),
  ],
);
