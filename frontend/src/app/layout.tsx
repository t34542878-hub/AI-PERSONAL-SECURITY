import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Personal Security — Your Personal AI Ecosystem",
  description:
    "Your Personal AI. Your Digital World. Your Complete Control. One intelligent ecosystem to protect your digital life, understand your world, and accomplish your everyday tasks.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
