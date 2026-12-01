import { PullRequestIcon } from "@/app/(marketing)/components/github/glyph";
import {
  PATCH_AUTHOR,
  PATCH_BASE,
  PATCH_BRANCH,
  PATCH_OPENED_TIME,
  PATCH_NUMBER,
  PATCH_TABS,
  PATCH_TITLE,
} from "@/app/(marketing)/lib/patch";

import type { PatchTab } from "@/app/(marketing)/lib/patch";

export function PullRequestHeader() {
  return (
    <header className="border-b border-gh-border">
      <h3 className="px-4 pt-4 text-[24px] leading-tight font-normal text-gh-fg md:text-[28px]">
        {PATCH_TITLE} <span className="text-gh-muted">#{PATCH_NUMBER}</span>
      </h3>
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2 px-4 pt-3 pb-4 text-[14px] text-gh-muted">
        <span className="inline-flex items-center gap-1 rounded-full bg-gh-open px-3 py-1 font-medium text-white">
          <PullRequestIcon />
          Open
        </span>
        <span>
          <span className="font-semibold text-gh-fg">{PATCH_AUTHOR}</span> wants to merge 1 commit
          into{" "}
          <span className="rounded-md bg-gh-hunk px-1.5 font-github-mono text-[12px] text-gh-blue">
            {PATCH_BASE}
          </span>{" "}
          from{" "}
          <span className="rounded-md bg-gh-hunk px-1.5 font-github-mono text-[12px] text-gh-blue">
            {PATCH_BRANCH}
          </span>{" "}
          opened {PATCH_OPENED_TIME}
        </span>
      </div>
      <nav className="flex gap-1 overflow-x-auto px-2">
        {PATCH_TABS.map((tab) => (
          <Tab key={tab.label} tab={tab} />
        ))}
      </nav>
    </header>
  );
}

function Tab({ tab }: { tab: PatchTab }) {
  const activeStyle = tab.isActive
    ? "border-gh-orange font-semibold text-gh-fg"
    : "border-transparent text-gh-fg";

  return (
    <span
      className={`flex shrink-0 items-center gap-2 border-b-2 px-3 py-2 text-[14px] ${activeStyle}`}
    >
      {tab.label}
      {tab.count === null ? null : (
        <span className="rounded-full bg-gh-button px-[6px] text-[12px] leading-[18px] font-medium text-gh-fg">
          {tab.count}
        </span>
      )}
    </span>
  );
}
