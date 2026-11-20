import Image from "next/image";
import Link from "next/link";

const MARK_PATH = "/branding/mark.svg";
const MARK_SIZE_IN_PIXELS = 24;

export function Logo() {
  return (
    <Link href="/" className="flex items-center gap-2 no-underline">
      <Image src={MARK_PATH} alt="" width={MARK_SIZE_IN_PIXELS} height={MARK_SIZE_IN_PIXELS} />
      <span className="text-lg font-semibold tracking-tight text-bone-bright">antibody</span>
    </Link>
  );
}
