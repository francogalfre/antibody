import Image from "next/image";

import { Identicon } from "@/app/(marketing)/components/github/identicon";

import type { Author } from "@/app/(marketing)/lib/author";

type AvatarProperties = {
  author: Author;
  sizeInPixels?: number;
};

const DEFAULT_SIZE_IN_PIXELS = 32;
const INITIALS_FONT_RATIO = 0.4;

export function Avatar({ author, sizeInPixels = DEFAULT_SIZE_IN_PIXELS }: AvatarProperties) {
  const boxStyle = { width: sizeInPixels, height: sizeInPixels };

  if (author.avatar !== null) {
    return (
      <Image
        src={author.avatar}
        alt=""
        width={sizeInPixels}
        height={sizeInPixels}
        unoptimized
        className="shrink-0 rounded-full border border-gh-border bg-gh-fg"
        style={boxStyle}
      />
    );
  }

  if (author.fallback === "identicon") {
    return <Identicon seed={author.name} sizeInPixels={sizeInPixels} />;
  }

  return (
    <span
      className="flex shrink-0 items-center justify-center rounded-full font-semibold text-white"
      style={{
        ...boxStyle,
        backgroundColor: author.color,
        fontSize: sizeInPixels * INITIALS_FONT_RATIO,
      }}
    >
      {author.initials}
    </span>
  );
}
