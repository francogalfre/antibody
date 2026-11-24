import type { PublishLogger } from "@/lib/publish/schema";

export function createStandardLogger(): PublishLogger {
  return {
    info(event, fields) {
      process.stdout.write(`${JSON.stringify({ event, ...fields })}\n`);
    },
  };
}
