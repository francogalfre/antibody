import "@fontsource-variable/hanken-grotesk";
import "@fontsource-variable/mona-sans";
import "@fontsource/geist-mono/400.css";
import "@fontsource/geist-mono/500.css";

import "@/styles/globals.css";

import { Toaster } from "@antibody/ui/toaster";

import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: { default: "Antibody", template: "%s - Antibody" },
  description:
    "Antibody keeps your repository ready for AI coding agents. It reads what reviewers and CI keep complaining about and opens small pull requests so the same problem does not come back.",
};

type RootLayoutProperties = {
  children: ReactNode;
};

export default function RootLayout({ children }: RootLayoutProperties) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-void">
        {children}
        <Toaster />
      </body>
    </html>
  );
}
