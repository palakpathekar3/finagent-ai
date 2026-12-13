"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import {
  LayoutDashboard,
  Bot,
  MessageSquare,
  Users,
  FileText,
  BarChart3,
  Landmark,
} from "lucide-react";

import { cn } from "@/lib/utils";

const navigation = [
  {
    name: "Dashboard",
    href: "/dashboard",
    icon: LayoutDashboard,
  },
  {
    name: "AI Assistant",
    href: "/assistant",
    icon: Bot,
  },
  {
    name: "Customer Enquiries",
    href: "/enquiries",
    icon: MessageSquare,
  },
  {
    name: "Lead Management",
    href: "/leads",
    icon: Users,
  },
  {
    name: "Document Intelligence",
    href: "/documents",
    icon: FileText,
  },
  {
    name: "AI Evaluations",
    href: "/evaluations",
    icon: BarChart3,
  },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex min-h-screen w-64 shrink-0 flex-col border-r border-slate-800 bg-slate-900">
      <div className="flex items-center gap-3 border-b border-slate-800 p-6">
        <div className="rounded-xl bg-blue-600 p-3">
          <Landmark className="h-6 w-6 text-white" />
        </div>

        <div>
          <h1 className="text-lg font-bold text-white">
            FinAgent AI
          </h1>
          <p className="text-xs text-slate-400">
            Financial Intelligence
          </p>
        </div>
      </div>

      <nav className="flex-1 space-y-2 p-4">
        <p className="mb-4 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Workspace
        </p>

        {navigation.map((item) => {
          const Icon = item.icon;

          const isActive =
            pathname === item.href ||
            pathname.startsWith(`${item.href}/`);

          return (
            <Link
              key={item.href}
              href={item.href}
              aria-current={isActive ? "page" : undefined}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-3 text-sm font-medium transition-colors",
                isActive
                  ? "bg-blue-600 text-white"
                  : "text-slate-400 hover:bg-slate-800 hover:text-white"
              )}
            >
              <Icon className="h-5 w-5 shrink-0" />
              <span>{item.name}</span>
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-slate-800 p-5">
        <p className="text-sm font-medium text-white">
          FinAgent AI
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Version 0.1.0
        </p>
      </div>
    </aside>
  );
}
