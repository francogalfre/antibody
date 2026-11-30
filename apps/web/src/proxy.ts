import { getSessionCookie } from "better-auth/cookies";
import { NextResponse } from "next/server";

import type { NextRequest } from "next/server";

const SIGN_IN_PATH = "/";
const PROTECTED_PATH = "/feedback";

export function proxy(request: NextRequest) {
  if (getSessionCookie(request)) {
    return NextResponse.next();
  }

  const signInUrl = request.nextUrl.clone();
  signInUrl.pathname = SIGN_IN_PATH;
  signInUrl.search = "";

  return NextResponse.redirect(signInUrl);
}

export const config = {
  matcher: [PROTECTED_PATH],
};
