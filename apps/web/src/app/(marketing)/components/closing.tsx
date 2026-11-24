import Image from "next/image";
import Link from "next/link";

import { CallToAction } from "@/app/(marketing)/components/cta";
import { Reveal } from "@/app/(marketing)/components/reveal";

type ClosingProperties = {
  isSignedIn: boolean;
};

type FooterLink = {
  label: string;
  href: string;
};

type FooterLinksProperties = {
  title: string;
  links: FooterLink[];
};

const REPOSITORY_URL = "https://github.com/francogalfre/antibody";
const FOOTER_IMAGE_QUALITY = 100;

const PRODUCT_LINKS: FooterLink[] = [
  { label: "How it works", href: "#how" },
  { label: "Features", href: "#features" },
];

const OPEN_SOURCE_LINKS: FooterLink[] = [
  { label: "GitHub", href: REPOSITORY_URL },
  { label: "Contributing", href: `${REPOSITORY_URL}/blob/main/CONTRIBUTING.md` },
  { label: "License", href: `${REPOSITORY_URL}/blob/main/LICENSE` },
];

export function Closing({ isSignedIn }: ClosingProperties) {
  return (
    <footer id="footer" className="relative isolate flex flex-col bg-infection-sky lg:block">
      <div className="relative order-2 aspect-[1672/941] w-full lg:order-none">
        <Image
          src="/branding/footer.webp"
          alt="A hooded figure stands on a cliff of ancient columns above a red sea under a pale moon"
          fill
          quality={FOOTER_IMAGE_QUALITY}
          sizes="100vw"
          className="object-cover object-center"
        />
      </div>
      <div className="relative order-1 flex flex-col gap-12 px-6 pt-20 pb-12 lg:absolute lg:inset-y-0 lg:left-0 lg:w-[56%] lg:justify-center lg:pt-0 lg:pb-0 lg:pl-20 xl:flex-row xl:items-center xl:justify-start xl:gap-24 xl:pl-[7%]">
        <Reveal isStaggered className="flex max-w-[19rem] flex-col items-start">
          <h2 className="font-display text-[clamp(1.75rem,2.6vw,2.25rem)] leading-[1.05] font-light tracking-[-0.03em] text-bone-bright">
            Every review comment, only once.
          </h2>
          <p className="mt-4 text-[15px] leading-relaxed text-bone-bright/90">
            Install it once. The next comment your team writes is the last one of its kind.
          </p>
          <div className="mt-6">
            <CallToAction isSignedIn={isSignedIn} />
          </div>
        </Reveal>
        <div className="grid grid-cols-2 gap-8">
          <FooterLinks title="Product" links={PRODUCT_LINKS} />
          <FooterLinks title="Open source" links={OPEN_SOURCE_LINKS} />
        </div>
      </div>
    </footer>
  );
}

function FooterLinks({ title, links }: FooterLinksProperties) {
  return (
    <div>
      <p className="text-[13px] font-medium text-bone-bright">{title}</p>
      <ul className="mt-3 space-y-2">
        {links.map((link) => (
          <li key={link.href}>
            <Link
              href={link.href}
              className="text-[14px] text-bone-bright/90 no-underline hover:text-bone-bright hover:underline"
            >
              {link.label}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
