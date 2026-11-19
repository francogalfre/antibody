"use server";

import { headers } from "next/headers";
import { redirect } from "next/navigation";

import { getAuthentication } from "@/authentication/server";

const SIGNED_IN_DESTINATION = "/repositories";

export async function signInWithGitHub(): Promise<void> {
  const response = await getAuthentication().api.signInSocial({
    body: { provider: "github", callbackURL: SIGNED_IN_DESTINATION },
    headers: await headers(),
  });

  if (response.url) {
    redirect(response.url);
  }
}

export async function signOut(): Promise<void> {
  await getAuthentication().api.signOut({ headers: await headers() });

  redirect("/");
}
