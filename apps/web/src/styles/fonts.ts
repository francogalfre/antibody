import { IBM_Plex_Mono, Manrope, Newsreader } from "next/font/google";

export const DISPLAY_FONT = Newsreader({
  subsets: ["latin"],
  weight: ["300", "400", "500"],
  style: ["normal", "italic"],
  display: "swap",
  variable: "--font-newsreader",
});

export const TEXT_FONT = Manrope({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-manrope",
});

export const MONO_FONT = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  display: "swap",
  variable: "--font-ibm-plex-mono",
});
