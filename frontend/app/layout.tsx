import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Service Management Platform",
  description: "Multi-tenant service, SLA, and incident management dashboard"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
