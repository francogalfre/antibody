import "@/styles/globals.css";

import { Toaster } from "@antibody/ui/toaster";

import { readSiteUrl } from "@/lib/environment/site";

import { DISPLAY_FONT, MONO_FONT, TEXT_FONT } from "@/styles/fonts";

import type { Metadata } from "next";
import type { ReactNode } from "react";

const SITE_TITLE = "Antibody. Every review comment, only once.";
const SITE_DESCRIPTION =
  "Antibody is a GitHub Action that groups the review comments and CI failures your repository keeps getting and opens small pull requests that fix the cause, so the same comment never comes back.";
const SOCIAL_IMAGE_PATH = "/branding/portal.webp";
const SOCIAL_IMAGE_WIDTH_IN_PIXELS = 1672;
const SOCIAL_IMAGE_HEIGHT_IN_PIXELS = 941;

export const metadata: Metadata = {
  metadataBase: readSiteUrl(),
  title: { default: SITE_TITLE, template: "%s | Antibody" },
  applicationName: "Antibody",
  description: SITE_DESCRIPTION,
  openGraph: {
    type: "website",
    siteName: "Antibody",
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    images: [
      {
        url: SOCIAL_IMAGE_PATH,
        width: SOCIAL_IMAGE_WIDTH_IN_PIXELS,
        height: SOCIAL_IMAGE_HEIGHT_IN_PIXELS,
        alt: "A hooded figure walks toward an ancient stone arch across a red desert",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    images: [SOCIAL_IMAGE_PATH],
  },
};

type RootLayoutProperties = {
  children: ReactNode;
};

export default function RootLayout({ children }: RootLayoutProperties) {
  return (
    <html
      lang="en"
      className={`${DISPLAY_FONT.variable} ${TEXT_FONT.variable} ${MONO_FONT.variable}`}
    >
      <body className="min-h-screen bg-void">
        {children}
        <Toaster />
      </body>
    </html>
  );
}
