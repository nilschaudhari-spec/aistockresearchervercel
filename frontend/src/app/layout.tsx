import type { Metadata } from "next";
import "./globals.css";
import { AuthBanner } from "@/components/layout/auth_banner";
import { Sidebar } from "@/components/layout/sidebar";
import { Topbar } from "@/components/layout/topbar";

export const metadata: Metadata = {
  title: "Agentic AI Stock Market Researcher (NSE | BSE | MCX)",
  description: "Evidence-based multi-agent quantitative research platform for Indian markets",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-950 text-slate-100 antialiased">
        <div className="flex min-h-screen">
          <Sidebar />
          <div className="flex flex-1 flex-col">
            <Topbar />
            <main className="flex-1 p-6">
              <AuthBanner />
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}
