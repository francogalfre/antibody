"use client";

import { useState } from "react";

import { Frame, FrameItem } from "@/app/(marketing)/components/demo/frame";
import { DEFAULT_RUNG_INDEX, LADDER_RUNGS } from "@/app/(marketing)/lib/demo";

export function FixPanel() {
  const [selectedIndex, setSelectedIndex] = useState(DEFAULT_RUNG_INDEX);
  const selectedRung = LADDER_RUNGS[selectedIndex];

  return (
    <Frame title="Writing the fix" meta="Strongest rung first">
      <ol className="grid gap-1 md:grid-cols-2">
        {LADDER_RUNGS.map((rung, index) => {
          const isSelected = index === selectedIndex;

          return (
            <FrameItem key={rung.label}>
              <li>
                <button
                  type="button"
                  aria-pressed={isSelected}
                  onClick={() => setSelectedIndex(index)}
                  className={`flex w-full cursor-pointer items-center gap-3 rounded-xl border px-4 py-3 text-left text-[14px] transition-colors duration-200 ${
                    isSelected
                      ? "border-infection/70 bg-infection/10 text-bone-bright"
                      : "border-transparent text-muted hover:bg-bone/[0.05] hover:text-bone"
                  }`}
                >
                  <span className="w-4 tabular-nums">{index + 1}</span>
                  <span>{rung.label}</span>
                  {index === DEFAULT_RUNG_INDEX ? (
                    <span className="ml-auto text-[12px] text-infection-text">Chosen</span>
                  ) : null}
                </button>
              </li>
            </FrameItem>
          );
        })}
      </ol>
      <FrameItem>
        <p className="min-h-12 px-4 pb-2 text-[14px] leading-relaxed text-bone/80">
          <span className="text-bone-bright">{selectedRung?.label}.</span> {selectedRung?.example}
          {selectedIndex === DEFAULT_RUNG_INDEX
            ? " A type cannot stop a call to console.log, so a lint rule wins."
            : ""}
        </p>
      </FrameItem>
    </Frame>
  );
}
