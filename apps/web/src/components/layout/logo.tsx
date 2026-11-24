import Image from "next/image";
import Link from "next/link";

const MARK_PATH = "/branding/mark.svg";
const MARK_SIZE_IN_PIXELS = 18;

type LogoProperties = {
  showWordmark?: boolean;
};

export function Logo({ showWordmark = true }: LogoProperties) {
  return (
    <Link href="/" className="flex items-center gap-2 no-underline" aria-label="Antibody">
      <Image
        src={MARK_PATH}
        alt=""
        width={MARK_SIZE_IN_PIXELS}
        height={MARK_SIZE_IN_PIXELS}
        className="-translate-y-px"
      />
      {showWordmark ? (
        <span className="font-sans text-[17px] leading-none font-semibold tracking-[-0.03em] text-bone-bright">
          antibody
        </span>
      ) : null}
    </Link>
  );
}
