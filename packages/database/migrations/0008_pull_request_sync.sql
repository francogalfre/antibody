ALTER TABLE "pull_requests" ADD COLUMN "title" text;--> statement-breakpoint
ALTER TABLE "pull_requests" ADD COLUMN "branch" text;--> statement-breakpoint
ALTER TABLE "pull_requests" ADD COLUMN "mode" "run_mode";--> statement-breakpoint
ALTER TABLE "pull_requests" ADD COLUMN "closed_at" timestamp with time zone;--> statement-breakpoint
ALTER TABLE "pull_requests" ADD COLUMN "synced_at" timestamp with time zone;