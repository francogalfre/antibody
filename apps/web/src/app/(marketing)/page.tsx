import { Closing } from "@/app/(marketing)/components/closing";
import { Faq } from "@/app/(marketing)/components/faq";
import { Hero } from "@/app/(marketing)/components/hero";
import { Principles } from "@/app/(marketing)/components/principles";
import { Process } from "@/app/(marketing)/components/process";
import { readSession } from "@/lib/auth/session";

export default async function LandingPage() {
  const session = await readSession();
  const isSignedIn = session !== null;

  return (
    <main>
      <Hero isSignedIn={isSignedIn} />
      <Process />
      <Principles />
      <Faq />
      <Closing isSignedIn={isSignedIn} />
    </main>
  );
}
