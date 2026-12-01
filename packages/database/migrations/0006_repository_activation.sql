CREATE TYPE "public"."schedule_kind" AS ENUM('daily', 'weekly', 'manual');--> statement-breakpoint
ALTER TABLE "repositories" ADD COLUMN "is_active" boolean DEFAULT false NOT NULL;--> statement-breakpoint
ALTER TABLE "repositories" ADD COLUMN "schedule_kind" "schedule_kind" DEFAULT 'weekly' NOT NULL;--> statement-breakpoint
ALTER TABLE "repositories" ADD COLUMN "schedule_weekday" integer DEFAULT 1 NOT NULL;