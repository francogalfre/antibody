import { Closing } from "@/app/(marketing)/components/closing";
import { Demo } from "@/app/(marketing)/components/demo/section";
import { Hero } from "@/app/(marketing)/components/hero";
import { How } from "@/app/(marketing)/components/how";
import { Problem } from "@/app/(marketing)/components/problem";
import { Proof } from "@/app/(marketing)/components/proof";
import { readSession } from "@/lib/auth/session";

export default async function LandingPage() {
  const session = await readSession();
  const isSignedIn = session !== null;

  return (
    <main className="bg-void">
      <Hero isSignedIn={isSignedIn} />
      <Problem />
      <Demo />
      <How />
      <Proof />
      <Closing isSignedIn={isSignedIn} />
    </main>
  );
}
