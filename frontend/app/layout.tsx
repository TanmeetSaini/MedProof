import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MedProof",
  description: "Check drug claims against the official FDA label",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}