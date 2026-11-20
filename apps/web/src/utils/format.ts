const ISO_DATE_LENGTH = 10;

export function humanizeIdentifier(identifier: string): string {
  return identifier.replaceAll("_", " ");
}

export function formatIsoDate(date: Date): string {
  return date.toISOString().slice(0, ISO_DATE_LENGTH);
}
