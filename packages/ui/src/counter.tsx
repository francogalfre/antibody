"use client";

import { useInView, useMotionValue, useReducedMotion, useSpring } from "motion/react";
import { useEffect, useRef } from "react";

import type { ComponentProps } from "react";

type CounterProperties = Omit<ComponentProps<"span">, "children"> & {
  value: number;
  decimalPlaces?: number;
};

const SPRING_OPTIONS = { stiffness: 90, damping: 50 } as const;

export function Counter({ value, decimalPlaces = 0, ...properties }: CounterProperties) {
  const elementReference = useRef<HTMLSpanElement>(null);

  const isInView = useInView(elementReference, { once: true });
  const shouldReduceMotion = useReducedMotion();

  const motionValue = useMotionValue(0);
  const springValue = useSpring(motionValue, SPRING_OPTIONS);

  useEffect(() => {
    if (isInView) {
      motionValue.set(value);
    }
  }, [isInView, motionValue, value]);

  useEffect(() => {
    return springValue.on("change", (latest) => {
      if (elementReference.current) {
        elementReference.current.textContent = latest.toFixed(decimalPlaces);
      }
    });
  }, [springValue, decimalPlaces]);

  const initialText = shouldReduceMotion
    ? value.toFixed(decimalPlaces)
    : (0).toFixed(decimalPlaces);

  return (
    <span ref={elementReference} {...properties}>
      {initialText}
    </span>
  );
}
