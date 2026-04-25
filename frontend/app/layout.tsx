import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "PersonaAI – AI Personal Brand Engine",
  description:
    "Turn GitHub, resume, and Notion into a world-class personal brand website in seconds.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
