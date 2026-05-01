import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Monroe County Crash Analysis",
  description: "AI-powered crash data analysis and infrastructure recommendations",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
