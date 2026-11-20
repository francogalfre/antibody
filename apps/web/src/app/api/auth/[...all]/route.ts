import { toNextJsHandler } from "better-auth/next-js";

import { getAuthentication } from "@/lib/auth/server";

export const dynamic = "force-dynamic";

export const { GET, POST } = toNextJsHandler((request) => getAuthentication().handler(request));
