"use client";

import { motion, useReducedMotion } from "motion/react";
import { Fragment } from "react";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { Variant } from "motion/react";

type TextAnimateElement = "h1" | "h2" | "h3" | "p" | "span";

type TextAnimateVariant = "blurIn" | "blurInUp" | "fadeIn";

type TextAnimateProperties = {
  children: string;
  as?: TextAnimateElement;
  variant?: TextAnimateVariant;
  delayInSeconds?: number;
  durationInSeconds?: number;
  staggerInSeconds?: number;
  className?: string;
};

type WordSegment = {
  id: string;
  word: string;
  isLast: boolean;
};

const MOTION_ELEMENTS = {
  h1: motion.h1,
  h2: motion.h2,
  h3: motion.h3,
  p: motion.p,
  span: motion.span,
} as const;

const REVEAL_EASE = [0.22, 1, 0.36, 1] as const;
const DEFAULT_DURATION_IN_SECONDS = 1.2;
const DEFAULT_STAGGER_IN_SECONDS = 0.08;
const BLUR_IN_PIXELS = 12;
const RISE_IN_PIXELS = 14;
const VIEWPORT_MARGIN = "0px 0px -10% 0px";
const WORD_SEPARATOR = " ";

const HIDDEN_VARIANTS = {
  blurIn: { opacity: 0, filter: `blur(${BLUR_IN_PIXELS}px)` },
  blurInUp: { opacity: 0, filter: `blur(${BLUR_IN_PIXELS}px)`, y: RISE_IN_PIXELS },
  fadeIn: { opacity: 0 },
} satisfies Record<TextAnimateVariant, Variant>;

function splitIntoWords(text: string): WordSegment[] {
  const words = text.split(WORD_SEPARATOR);

  return words.map((word, position) => ({
    id: `${position}-${word}`,
    word,
    isLast: position === words.length - 1,
  }));
}

export function TextAnimate({
  children,
  as = "p",
  variant = "blurInUp",
  delayInSeconds = 0,
  durationInSeconds = DEFAULT_DURATION_IN_SECONDS,
  staggerInSeconds = DEFAULT_STAGGER_IN_SECONDS,
  className,
}: TextAnimateProperties) {
  const isReducedMotion = useReducedMotion();
  const Component = MOTION_ELEMENTS[as];

  const containerVariants = {
    hidden: {},
    show: { transition: { delayChildren: delayInSeconds, staggerChildren: staggerInSeconds } },
  };

  const wordVariants = {
    hidden: HIDDEN_VARIANTS[variant],
    show: {
      opacity: 1,
      filter: "blur(0px)",
      y: 0,
      transition: { duration: durationInSeconds, ease: REVEAL_EASE },
    },
  };

  return (
    <Component
      className={mergeClassNames("text-balance", className)}
      variants={containerVariants}
      initial={isReducedMotion ? "show" : "hidden"}
      whileInView="show"
      viewport={{ once: true, margin: VIEWPORT_MARGIN }}
    >
      <span className="sr-only">{children}</span>
      <span aria-hidden="true">
        {splitIntoWords(children).map((segment) => (
          <Fragment key={segment.id}>
            <motion.span variants={wordVariants} className="inline-block">
              {segment.word}
            </motion.span>
            {segment.isLast ? null : WORD_SEPARATOR}
          </Fragment>
        ))}
      </span>
    </Component>
  );
}
