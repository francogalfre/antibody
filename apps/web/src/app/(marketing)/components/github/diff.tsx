import { ChevronIcon } from "@/app/(marketing)/components/github/glyph";
import { countLines, numberDiffLines } from "@/app/(marketing)/lib/diff";

import type { DiffFile, DiffLineKind, NumberedDiffLine } from "@/app/(marketing)/lib/diff";

type DiffFileCardProperties = {
  file: DiffFile;
};

type DiffTableProperties = {
  file: DiffFile;
};

const CODE_BACKGROUNDS = {
  added: "bg-gh-add",
  removed: "bg-gh-remove",
  context: "",
} satisfies Record<DiffLineKind, string>;

const NUMBER_BACKGROUNDS = {
  added: "bg-gh-add-number text-gh-fg",
  removed: "bg-gh-remove-number text-gh-fg",
  context: "text-gh-line",
} satisfies Record<DiffLineKind, string>;

const LINE_MARKS = { added: "+", removed: "-", context: " " } satisfies Record<
  DiffLineKind,
  string
>;

export function DiffFileCard({ file }: DiffFileCardProperties) {
  const additions = countLines(file.lines, "added");
  const deletions = countLines(file.lines, "removed");

  return (
    <div className="overflow-hidden rounded-md border border-gh-border bg-gh-canvas">
      <div className="flex items-center gap-2 border-b border-gh-border bg-gh-subtle px-3 py-2 font-github-mono text-[12px]">
        <ChevronIcon size={16} className="text-gh-muted" />
        <span className="text-gh-green">+{additions}</span>
        <span className="text-gh-red">-{deletions}</span>
        <span className="text-gh-fg">{file.path}</span>
      </div>
      <DiffTable file={file} />
    </div>
  );
}

export function DiffTable({ file }: DiffTableProperties) {
  const lines = numberDiffLines(file.lines, file.oldStart, file.newStart);

  return (
    <div className="overflow-x-auto font-github-mono text-[12px] leading-5">
      <div className="flex min-w-max bg-gh-hunk text-gh-muted">
        <span className="w-[100px] shrink-0 bg-gh-hunk" />
        <span className="px-4 py-[3px]">{file.hunk}</span>
      </div>
      {lines.map((line) => (
        <DiffRow key={`${file.path}-${line.oldNumber}-${line.newNumber}`} line={line} />
      ))}
    </div>
  );
}

function DiffRow({ line }: { line: NumberedDiffLine }) {
  return (
    <div className={`flex min-w-max ${CODE_BACKGROUNDS[line.kind]}`}>
      <span
        className={`w-[50px] shrink-0 px-2 text-right select-none ${NUMBER_BACKGROUNDS[line.kind]}`}
      >
        {line.oldNumber}
      </span>
      <span
        className={`w-[50px] shrink-0 px-2 text-right select-none ${NUMBER_BACKGROUNDS[line.kind]}`}
      >
        {line.newNumber}
      </span>
      <span className="pr-4 pl-2 whitespace-pre text-gh-fg">
        {LINE_MARKS[line.kind]}
        {line.text}
      </span>
    </div>
  );
}
