import { toNextJsHandler } from "better-auth/next-js";

import { getAuthentication } from "@/authentication/server";

export const dynamic = "force-dynamic";

export const { GET, POST } = toNextJsHandler((request) => getAuthentication().handler(request));
