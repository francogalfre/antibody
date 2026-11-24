"use client";

import { useEffect, useRef, useState } from "react";

import type { CSSProperties, ReactNode } from "react";

type RevealProperties = {
  children: ReactNode;
  className?: string;
  delayInMilliseconds?: number;
  isStaggered?: boolean;
};

type RevealStyle = CSSProperties & {
  "--reveal-delay": string;
};

const VISIBLE_THRESHOLD = 0.15;
const VIEWPORT_BOTTOM_MARGIN = "0px 0px -8% 0px";

export function Reveal({
  children,
  className,
  delayInMilliseconds = 0,
  isStaggered = false,
}: RevealProperties) {
  const elementReference = useRef<HTMLDivElement>(null);
  const [isShown, setIsShown] = useState(false);

  useEffect(() => {
    const element = elementReference.current;

    if (element === null) {
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setIsShown(true);
          observer.disconnect();
        }
      },
      { threshold: VISIBLE_THRESHOLD, rootMargin: VIEWPORT_BOTTOM_MARGIN },
    );

    observer.observe(element);

    return () => observer.disconnect();
  }, []);

  const style: RevealStyle = { "--reveal-delay": `${delayInMilliseconds}ms` };
  const state = isShown ? "shown" : "hidden";
  const stateAttributes = isStaggered ? { "data-reveal-stagger": state } : { "data-reveal": state };

  return (
    <div ref={elementReference} {...stateAttributes} className={className} style={style}>
      {children}
    </div>
  );
}
