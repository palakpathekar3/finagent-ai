"use client";

import {
  CheckCircle2,
  ShieldAlert,
  AlertTriangle,
  CircleMinus,
  Network,
} from "lucide-react";

import type { AgentExecutionStep } from "@/types/api";

interface Props {
  steps: AgentExecutionStep[];
}

function StatusIcon({ status }: { status: string }) {
  if (status === "passed" || status === "completed") {
    return (
      <CheckCircle2 className="h-5 w-5 text-emerald-500" />
    );
  }

  if (status === "blocked") {
    return (
      <ShieldAlert className="h-5 w-5 text-red-500" />
    );
  }

  if (status === "fallback") {
    return (
      <AlertTriangle className="h-5 w-5 text-amber-500" />
    );
  }

  return (
    <CircleMinus className="h-5 w-5 text-slate-400" />
  );
}

export default function AgentExecutionTrace({
  steps,
}: Props) {
  if (!steps.length) return null;

  const totalLatency = steps.reduce(
    (sum, step) => sum + step.latency_ms,
    0,
  );

  return (
    <section className="rounded-xl border border-slate-700 bg-slate-900 p-4">
      <div className="mb-4 flex items-center gap-2">
        <Network className="h-5 w-5 text-indigo-400" />
        <h3 className="font-semibold text-white">
          Agent Execution Trace
        </h3>
      </div>

      <div className="space-y-4">
        {steps.map((step, index) => {
          const percentage = totalLatency
            ? (step.latency_ms / totalLatency) * 100
            : 0;

          return (
            <div
              key={`${step.agent_name}-${index}`}
              className="flex items-start gap-3"
            >
              <StatusIcon status={step.status} />

              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-sm font-medium text-slate-200">
                    {step.agent_name}
                  </p>

                  <span className="text-xs text-slate-400">
                    {step.latency_ms.toFixed(2)} ms
                  </span>
                </div>

                <p className="mt-1 text-xs capitalize text-slate-400">
                  {step.status}
                </p>

                <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-slate-700">
                  <div
                    className="h-full rounded-full bg-indigo-500"
                    style={{
                      width: `${Math.min(percentage, 100)}%`,
                    }}
                  />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="mt-4 border-t border-slate-700 pt-3 text-xs text-slate-400">
        {steps.length} execution steps ·{" "}
        {totalLatency.toFixed(2)} ms recorded step time
      </div>
    </section>
  );
}
