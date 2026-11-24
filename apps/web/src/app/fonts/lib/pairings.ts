import {
  GEIST,
  GEIST_MONO,
  IBM_PLEX_MONO,
  INTER,
  INTER_TIGHT,
  JETBRAINS_MONO,
  MANROPE,
  MONA_SANS,
  NEWSREADER,
  SPACE_GROTESK,
  SYNE,
} from "@/app/fonts/lib/families";

export type Typeface = {
  name: string;
  family: string;
};

export type Pairing = {
  id: string;
  display: Typeface;
  displayWeight: number;
  displayTracking: string;
  text: Typeface;
  mono: Typeface;
  note: string;
};

export const PAIRINGS: Pairing[] = [
  {
    id: "current",
    display: { name: "Mona Sans", family: MONA_SANS.style.fontFamily },
    displayWeight: 400,
    displayTracking: "-0.03em",
    text: { name: "Inter", family: INTER.style.fontFamily },
    mono: { name: "Geist Mono", family: GEIST_MONO.style.fontFamily },
    note: "The current pick. GitHub's own typeface, neutral and wide enough to feel cinematic.",
  },
  {
    id: "serif",
    display: { name: "Newsreader", family: NEWSREADER.style.fontFamily },
    displayWeight: 300,
    displayTracking: "-0.025em",
    text: { name: "Inter", family: INTER.style.fontFamily },
    mono: { name: "Geist Mono", family: GEIST_MONO.style.fontFamily },
    note: "A light serif headline, the closest to the Mist references. Calm and editorial.",
  },
  {
    id: "tight",
    display: { name: "Inter Tight", family: INTER_TIGHT.style.fontFamily },
    displayWeight: 300,
    displayTracking: "-0.04em",
    text: { name: "Inter", family: INTER.style.fontFamily },
    mono: { name: "Geist Mono", family: GEIST_MONO.style.fontFamily },
    note: "Light and tight, like Pluto. Disappears and lets the image lead.",
  },
  {
    id: "geist",
    display: { name: "Geist", family: GEIST.style.fontFamily },
    displayWeight: 400,
    displayTracking: "-0.035em",
    text: { name: "Geist", family: GEIST.style.fontFamily },
    mono: { name: "Geist Mono", family: GEIST_MONO.style.fontFamily },
    note: "One family for everything, Vercel style. Clean, but the most common in 2026.",
  },
  {
    id: "grotesk",
    display: { name: "Space Grotesk", family: SPACE_GROTESK.style.fontFamily },
    displayWeight: 400,
    displayTracking: "-0.03em",
    text: { name: "Inter", family: INTER.style.fontFamily },
    mono: { name: "JetBrains Mono", family: JETBRAINS_MONO.style.fontFamily },
    note: "Quirky geometry that reads as developer tooling. More personality, less calm.",
  },
  {
    id: "syne",
    display: { name: "Syne", family: SYNE.style.fontFamily },
    displayWeight: 500,
    displayTracking: "-0.02em",
    text: { name: "Manrope", family: MANROPE.style.fontFamily },
    mono: { name: "IBM Plex Mono", family: IBM_PLEX_MONO.style.fontFamily },
    note: "Wide and dramatic, a film poster headline. The boldest option.",
  },
];
