import { readSession } from "@/authentication/session";
import { Hero } from "@/landing/hero";
import { Process } from "@/landing/process";

export default async function LandingPage() {
  const session = await readSession();

  return (
    <main>
      <Hero isSignedIn={session !== null} />
      <Process />
    </main>
  );
}
