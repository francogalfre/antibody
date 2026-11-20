import Link from "next/link";

import { Button } from "@antibody/ui/button";

import { signInWithGitHub } from "@/lib/auth/actions";

type CallToActionProperties = {
  isSignedIn: boolean;
};

export function CallToAction({ isSignedIn }: CallToActionProperties) {
  if (isSignedIn) {
    return (
      <Button variant="primary" asChild>
        <Link href="/repositories">Open your repositories</Link>
      </Button>
    );
  }

  return (
    <form action={signInWithGitHub}>
      <Button variant="primary" type="submit">
        Sign in with GitHub
      </Button>
    </form>
  );
}
