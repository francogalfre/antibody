import { z } from "zod";

const DEVELOPMENT_SITE_URL = "http://localhost:3000";

const siteEnvironmentSchema = z.object({
  ANTIBODY_PUBLIC_URL: z.url().catch(DEVELOPMENT_SITE_URL),
});

export function readSiteUrl(): URL {
  return new URL(siteEnvironmentSchema.parse(process.env).ANTIBODY_PUBLIC_URL);
}
