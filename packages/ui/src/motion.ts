export const EASE_SIGNATURE = [0.16, 1, 0.3, 1] as const;
export const EASE_UI = [0, 0, 0.2, 1] as const;

export const FEEDBACK_DURATION_IN_SECONDS = 0.2;
export const STATE_DURATION_IN_SECONDS = 0.3;
export const LAYOUT_DURATION_IN_SECONDS = 0.4;

export const RISE_DISTANCE_IN_PIXELS = 8;

export const FEEDBACK_TRANSITION = {
  duration: FEEDBACK_DURATION_IN_SECONDS,
  ease: EASE_UI,
} as const;

export const STATE_TRANSITION = {
  duration: STATE_DURATION_IN_SECONDS,
  ease: EASE_UI,
} as const;

export const LAYOUT_TRANSITION = {
  duration: LAYOUT_DURATION_IN_SECONDS,
  ease: EASE_SIGNATURE,
} as const;

export const HIDDEN_RISEN = { opacity: 0, y: RISE_DISTANCE_IN_PIXELS } as const;
export const SHOWN_RISEN = { opacity: 1, y: 0 } as const;
