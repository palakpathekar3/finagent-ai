import {
  Database,
  Layers,
  Timer,
} from "lucide-react";

interface RAGMetricsProps {
  ragEnabled: boolean;
  retrievedChunks: number;
  retrievalLatencyMs: number;
}

export default function RAGMetrics({
  ragEnabled,
  retrievedChunks,
  retrievalLatencyMs,
}: RAGMetricsProps) {
  if (!ragEnabled) {
    return null;
  }

  return (
    <div className="mt-3 flex flex-wrap items-center gap-2">
      <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-2.5 py-1 text-xs text-emerald-400">
        <Database className="h-3 w-3" />
        RAG enabled
      </span>

      <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-800 px-2.5 py-1 text-xs text-slate-300">
        <Layers className="h-3 w-3" />
        {retrievedChunks} chunks
      </span>

      <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-800 px-2.5 py-1 text-xs text-slate-300">
        <Timer className="h-3 w-3" />
        Retrieval: {retrievalLatencyMs.toFixed(0)} ms
      </span>
    </div>
  );
}
