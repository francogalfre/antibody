import type { PublishLimiter } from "@/lib/publish/schema";

export const PUBLISH_LIMIT_PER_WINDOW = 20;
export const PUBLISH_WINDOW_IN_MILLISECONDS = 60 * 60 * 1000;

export function createPublishLimiter(
  readClock: () => number,
  limitPerWindow: number = PUBLISH_LIMIT_PER_WINDOW,
  windowInMilliseconds: number = PUBLISH_WINDOW_IN_MILLISECONDS,
): PublishLimiter {
  const requestTimes = new Map<string, number[]>();

  return {
    isAllowed(repository: string): boolean {
      const now = readClock();
      const recent = (requestTimes.get(repository) ?? []).filter(
        (time) => now - time < windowInMilliseconds,
      );

      if (recent.length >= limitPerWindow) {
        requestTimes.set(repository, recent);

        return false;
      }

      requestTimes.set(repository, [...recent, now]);

      return true;
    },
  };
}
