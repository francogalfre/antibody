import { index, pgTable, uuid, vector } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { problems } from "@antibody/database/schema/problems";
import { organizationReference } from "@antibody/database/schema/tenant";

export const EMBEDDING_DIMENSIONS = 384;

export const embeddings = pgTable(
  "embeddings",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    problemId: uuid("problem_id")
      .notNull()
      .unique()
      .references(() => problems.id, { onDelete: "cascade" }),
    embedding: vector("embedding", { dimensions: EMBEDDING_DIMENSIONS }).notNull(),
    createdAt: createdAt(),
  },
  (table) => [
    index("embeddings_embedding_index").using("hnsw", table.embedding.op("vector_cosine_ops")),
    isolateByOrganization("embeddings", table.organizationId),
  ],
);
