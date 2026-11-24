import Link from "next/link";

import { Button } from "@antibody/ui/button";
import { ArrowRight01Icon, GithubIcon } from "hugeicons-react";

import { signInWithGitHub } from "@/lib/auth/actions";

type CallToActionProperties = {
  isSignedIn: boolean;
};

const BUTTON_CLASS_NAME =
  "group h-11 gap-2.5 px-5 text-[15px] transition-[transform,background-color] duration-200 active:scale-[0.98]";
const ARROW_WRAPPER_CLASS_NAME =
  "-ml-2.5 inline-flex w-0 -translate-x-1 overflow-hidden opacity-0 transition-[width,margin,transform,opacity] duration-300 ease-reveal group-hover:ml-0 group-hover:w-4 group-hover:translate-x-0 group-hover:opacity-100";

export function CallToAction({ isSignedIn }: CallToActionProperties) {
  if (isSignedIn) {
    return (
      <Button variant="primary" className={BUTTON_CLASS_NAME} asChild>
        <Link href="/repositories">
          Open your repositories
          <span className={ARROW_WRAPPER_CLASS_NAME}>
            <ArrowRight01Icon size={16} strokeWidth={2} className="shrink-0" />
          </span>
        </Link>
      </Button>
    );
  }

  return (
    <form action={signInWithGitHub}>
      <Button variant="primary" type="submit" className={BUTTON_CLASS_NAME}>
        <GithubIcon size={18} strokeWidth={2} />
        Continue with GitHub
        <span className={ARROW_WRAPPER_CLASS_NAME}>
          <ArrowRight01Icon size={16} strokeWidth={2} className="shrink-0" />
        </span>
      </Button>
    </form>
  );
}
