import {
  Geist,
  Geist_Mono,
  IBM_Plex_Mono,
  Inter,
  Inter_Tight,
  JetBrains_Mono,
  Manrope,
  Mona_Sans,
  Newsreader,
  Space_Grotesk,
  Syne,
} from "next/font/google";

export const MONA_SANS = Mona_Sans({ subsets: ["latin"], display: "swap" });
export const NEWSREADER = Newsreader({
  subsets: ["latin"],
  weight: ["300", "400"],
  display: "swap",
});
export const INTER_TIGHT = Inter_Tight({
  subsets: ["latin"],
  weight: ["300", "400"],
  display: "swap",
});
export const GEIST = Geist({ subsets: ["latin"], display: "swap" });
export const SPACE_GROTESK = Space_Grotesk({ subsets: ["latin"], display: "swap" });
export const SYNE = Syne({ subsets: ["latin"], display: "swap" });
export const INTER = Inter({ subsets: ["latin"], display: "swap" });
export const MANROPE = Manrope({ subsets: ["latin"], display: "swap" });
export const GEIST_MONO = Geist_Mono({ subsets: ["latin"], display: "swap" });
export const JETBRAINS_MONO = JetBrains_Mono({ subsets: ["latin"], display: "swap" });
export const IBM_PLEX_MONO = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400"],
  display: "swap",
});
