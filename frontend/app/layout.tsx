
import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

// FinAgent AI application metadata
export const metadata: Metadata = {
  title: "FinAgent AI | Intelligent FinTech Automation",

  description:
    "A full-stack Agentic AI platform for financial automation, customer assistance, lead management, document intelligence and AI evaluation.",

  applicationName: "FinAgent AI",

  keywords: [
    "Agentic AI",
    "FinTech",
    "Financial Automation",
    "Artificial Intelligence",
    "LLM",
    "Next.js",
    "FastAPI",
    "LangGraph",
  ],

  authors: [{ name: "Palak Pathekar" }],
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        {children}
      </body>
    </html>
  );
}
