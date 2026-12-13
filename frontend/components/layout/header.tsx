"use client";

import { useEffect, useState } from "react";
import { usePathname } from "next/navigation";
import { Activity, UserCircle } from "lucide-react";
import { getHealth } from "@/lib/api";

const pageTitles: Record<string, string> = {
  "/dashboard": "Dashboard",
  "/assistant": "AI Assistant",
  "/enquiries": "Customer Enquiries",
  "/leads": "Lead Management",
  "/documents": "Document Intelligence",
  "/evaluations": "AI Evaluations",
};

export default function Header() {
  const pathname = usePathname();

  const [status, setStatus] = useState<
    "checking" | "online" | "offline"
  >("checking");

  useEffect(() => {
    let active = true;

    async function checkHealth() {
      try {
        const response = await getHealth();

        if (active) {
          setStatus(
            response.status === "healthy"
              ? "online"
              : "offline"
          );
        }
      } catch {
        if (active) {
          setStatus("offline");
        }
      }
    }

    void checkHealth();

    const interval = setInterval(checkHealth, 30000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <header className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 bg-slate-900 px-6 py-4">
      <div>
        <h2 className="text-xl font-semibold text-white">
          {pageTitles[pathname] || "FinAgent AI"}
        </h2>

        <p className="mt-1 text-sm text-slate-400">
          Financial Automation Workspace
        </p>
      </div>

      <div className="flex items-center gap-5">
        <div
          role="status"
          className="flex items-center gap-2 rounded-lg border border-slate-700 px-3 py-2"
        >
          <Activity
            className={`h-4 w-4 ${
              status === "online"
                ? "text-emerald-400"
                : status === "offline"
                ? "text-red-400"
                : "text-amber-400"
            }`}
          />

          <span className="text-sm text-slate-300">
            API {status}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <UserCircle className="h-8 w-8 text-blue-400" />

          <div>
            <p className="text-sm font-medium text-white">
              Demo User
            </p>

            <p className="text-xs text-slate-400">
              Demo Workspace
            </p>
          </div>
        </div>
      </div>
    </header>
  );
}
