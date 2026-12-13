import type { ReactNode } from "react";

import Sidebar from "@/components/layout/sidebar";
import Header from "@/components/layout/header";

interface AppShellProps {
  children: ReactNode;
}

export default function AppShell({
  children,
}: AppShellProps) {
  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">

      <Sidebar />

      <div className="flex min-w-0 flex-1 flex-col">

        <Header />

        <main className="flex-1 overflow-x-auto p-4 md:p-6 lg:p-8">
          {children}
        </main>

        <footer className="border-t border-slate-800 px-6 py-4 text-center text-xs text-slate-500">
          FinAgent AI | Financial Automation Platform
        </footer>

      </div>
    </div>
  );
}
