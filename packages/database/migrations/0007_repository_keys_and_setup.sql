ALTER TABLE "api_keys" DROP CONSTRAINT "api_keys_organization_provider_unique";--> statement-breakpoint
ALTER TABLE "api_keys" ADD COLUMN "repository_id" uuid;--> statement-breakpoint
ALTER TABLE "repositories" ADD COLUMN "setup_pull_request_url" text;--> statement-breakpoint
ALTER TABLE "api_keys" ADD CONSTRAINT "api_keys_repository_id_repositories_id_fk" FOREIGN KEY ("repository_id") REFERENCES "public"."repositories"("id") ON DELETE cascade ON UPDATE no action;--> statement-breakpoint
CREATE UNIQUE INDEX "api_keys_organization_provider_unique" ON "api_keys" USING btree ("organization_id","provider") WHERE "api_keys"."repository_id" is null;--> statement-breakpoint
CREATE UNIQUE INDEX "api_keys_repository_provider_unique" ON "api_keys" USING btree ("repository_id","provider") WHERE "api_keys"."repository_id" is not null;