const ISO_DATE_LENGTH = 10;
const MILLISECONDS_PER_SECOND = 1000;

const SECONDS_PER_UNIT = [
  { unit: "year", seconds: 31_536_000 },
  { unit: "month", seconds: 2_592_000 },
  { unit: "day", seconds: 86_400 },
  { unit: "hour", seconds: 3_600 },
  { unit: "minute", seconds: 60 },
] as const;

export function humanizeIdentifier(identifier: string): string {
  return identifier.replaceAll("_", " ");
}

export function formatIsoDate(date: Date): string {
  return date.toISOString().slice(0, ISO_DATE_LENGTH);
}

export function formatRelativeTime(date: Date, now: Date): string {
  const elapsedInSeconds = Math.max(0, (now.getTime() - date.getTime()) / MILLISECONDS_PER_SECOND);
  const match = SECONDS_PER_UNIT.find((candidate) => elapsedInSeconds >= candidate.seconds);

  if (!match) {
    return "just now";
  }

  const count = Math.floor(elapsedInSeconds / match.seconds);

  return `${count} ${match.unit}${count === 1 ? "" : "s"} ago`;
}
