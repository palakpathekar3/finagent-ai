import { BookOpen, FileText } from "lucide-react";

import type { SourceCitation } from "@/types/api";

interface SourceCitationsProps {
  sources: SourceCitation[];
}

export default function SourceCitations({
  sources,
}: SourceCitationsProps) {
  if (!sources.length) {
    return null;
  }

  return (
    <section className="mt-4 border-t border-slate-700 pt-4">
      <div className="mb-3 flex items-center gap-2">
        <BookOpen className="h-4 w-4 text-indigo-400" />

        <h3 className="text-sm font-semibold text-slate-200">
          Knowledge Base Sources
        </h3>

        <span className="rounded-full bg-indigo-500/10 px-2 py-1 text-xs text-indigo-300">
          {sources.length} citations
        </span>
      </div>

      <div className="grid gap-2 sm:grid-cols-2">
        {sources.map((source) => {
          const barWidth =
            Math.max(0, Math.min(1, source.score)) * 100;

          return (
            <article
              key={source.citation_id}
              className="min-w-0 rounded-xl border border-slate-700 bg-slate-900/60 p-3"
            >
              <div className="flex items-start gap-2">
                <FileText className="mt-1 h-4 w-4 shrink-0 text-indigo-400" />

                <div className="min-w-0 flex-1">
                  <p className="break-all text-xs font-medium text-slate-200">
                    [{source.citation_id}] {source.source}
                  </p>

                  {source.page !== null && (
                    <p className="mt-1 text-xs text-slate-400">
                      Page {source.page}
                    </p>
                  )}
                </div>
              </div>

              <div className="mt-3 flex justify-between text-xs text-slate-400">
                <span>Cosine similarity</span>
                <span>{source.score.toFixed(4)}</span>
              </div>

              <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-indigo-500"
                  style={{ width: `${barWidth}%` }}
                />
              </div>

              <p className="mt-2 break-all font-mono text-[10px] text-slate-500">
                Chunk: {source.chunk_id.slice(0, 16)}
              </p>
            </article>
          );
        })}
      </div>

      <p className="mt-3 text-xs text-slate-500">
        Sources are synthetic educational documents.
        Similarity scores do not represent factual accuracy.
      </p>
    </section>
  );
}
