import { ShieldCheck, ShieldAlert } from "lucide-react";

import type { SafetyResult } from "@/types/api";

interface Props {
  safety: SafetyResult;
  requiresHuman: boolean;
}

export default function SafetyStatus({
  safety,
  requiresHuman,
}: Props) {
  const safe = safety.is_safe;

  return (
    <section
      className={`rounded-xl border p-4 ${
        safe
          ? "border-emerald-500/30 bg-emerald-50"
          : "border-red-500/30 bg-red-500/10"
      }`}
    >
      <div className="flex items-start gap-3">
        {safe ? (
          <ShieldCheck className="h-5 w-5 text-emerald-600" />
        ) : (
          <ShieldAlert className="h-5 w-5 text-red-600" />
        )}

        <div>
          <h3 className="text-sm font-semibold text-white">
            {safe ? "Safety checks passed" : "Request blocked"}
          </h3>

          <p className="mt-1 text-sm text-slate-400">
            {safety.reason}
          </p>

          {requiresHuman && (
            <p className="mt-2 text-sm font-medium text-amber-400">
              Human review required. No support ticket
              has been created automatically.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
