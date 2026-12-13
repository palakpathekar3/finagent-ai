import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface StatCardProps {
  title: string;
  value: string | number;
  description: string;
  icon: LucideIcon;
  color?: "blue" | "purple" | "orange" | "green";
}

const colorStyles = {
  blue: "bg-blue-500/10 text-blue-400",
  purple: "bg-purple-500/10 text-purple-400",
  orange: "bg-orange-500/10 text-orange-400",
  green: "bg-emerald-500/10 text-emerald-400",
};

export default function StatCard({
  title,
  value,
  description,
  icon: Icon,
  color = "blue",
}: StatCardProps) {
  return (
    <article className="rounded-xl border border-slate-800 bg-slate-900 p-5 transition-colors hover:border-slate-600">
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm font-medium text-slate-400">
          {title}
        </p>

        <div
          className={cn(
            "rounded-lg p-3",
            colorStyles[color]
          )}
        >
          <Icon className="h-5 w-5" />
        </div>
      </div>

      <h3 className="mt-4 break-words text-2xl font-bold text-white">
        {value}
      </h3>

      <p className="mt-2 text-xs text-slate-500">
        {description}
      </p>
    </article>
  );
}
