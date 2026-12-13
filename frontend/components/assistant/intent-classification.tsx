import { BrainCircuit } from "lucide-react";

import type { IntentClassification } from "@/types/api";

interface Props {
  classification: IntentClassification | null;
}

export default function IntentClassificationCard({
  classification,
}: Props) {
  if (!classification) return null;

  const confidence = Math.min(
    Math.max(classification.confidence * 100, 0),
    100,
  );

  return (
    <section className="rounded-xl border border-slate-700 bg-slate-900 p-4">
      <div className="flex items-center gap-2">
        <BrainCircuit className="h-5 w-5 text-indigo-400" />

        <h3 className="font-semibold text-white">
          Intent Classification
        </h3>
      </div>

      <div className="mt-4 flex items-center justify-between gap-2">
        <span className="rounded-lg bg-indigo-500/15 px-3 py-1 text-sm font-medium capitalize text-indigo-300">
          {classification.intent.replaceAll("_", " ")}
        </span>

        <span className="text-sm font-semibold text-slate-300">
          {confidence.toFixed(1)}%
        </span>
      </div>

      <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-700">
        <div
          className="h-full rounded-full bg-indigo-500"
          style={{ width: `${confidence}%` }}
        />
      </div>

      <p className="mt-3 text-sm leading-relaxed text-slate-400">
        {classification.reasoning}
      </p>

      <p className="mt-2 text-xs text-slate-400">
        Model-reported confidence, not calibrated accuracy.
      </p>
    </section>
  );
}
