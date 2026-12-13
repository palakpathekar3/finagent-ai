"use client";

import { useEffect, useState } from "react";
import {
  Files,
  FileText,
  Database,
  Layers,
  Cpu,
  RefreshCw,
  Search,
  Loader2,
  AlertCircle,
  ShieldCheck,
} from "lucide-react";

import AppShell from "@/components/layout/app-shell";
import { getDocuments } from "@/lib/api";
import type { DocumentCatalogue } from "@/types/api";

function formatBytes(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;

  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KiB`;
  }

  return `${(bytes / (1024 * 1024)).toFixed(2)} MiB`;
}

export default function DocumentsPage() {
  const [catalogue, setCatalogue] =
    useState<DocumentCatalogue | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function loadDocuments() {
      try {
        const response = await getDocuments(
          controller.signal
        );

        if (!response.data) {
          throw new Error("Knowledge base is unavailable.");
        }

        if (!controller.signal.aborted) {
          setCatalogue(response.data);
          setError("");
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load documents."
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    void loadDocuments();

    return () => controller.abort();
  }, [refreshKey]);

  function refresh() {
    setLoading(true);
    setError("");
    setRefreshKey((previous) => previous + 1);
  }

  const stats = catalogue?.stats;

  const documents = catalogue?.documents ?? [];

  const filteredDocuments = documents.filter(
    (document) =>
      document.filename
        .toLowerCase()
        .includes(search.trim().toLowerCase())
  );

  const coverage = stats?.total_chunks
    ? (stats.indexed_vectors / stats.total_chunks) * 100
    : 0;

  const metrics = [
    {
      label: "Total Documents",
      value: stats?.total_documents ?? "--",
      icon: Files,
    },
    {
      label: "Generated Chunks",
      value: stats?.total_chunks ?? "--",
      icon: Layers,
    },
    {
      label: "Indexed Vectors",
      value: stats?.indexed_vectors ?? "--",
      icon: Database,
    },
    {
      label: "Embedding Dimensions",
      value: stats?.embedding_dimension ?? "--",
      icon: Cpu,
    },
  ];

  return (
    <AppShell>
      <div className="space-y-6">

        {/* Page header */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="rounded-xl bg-teal-500/15 p-3">
              <Files className="h-8 w-8 text-teal-400" />
            </div>

            <div>
              <h1 className="text-2xl font-bold text-white">
                Document Intelligence
              </h1>

              <p className="mt-1 text-sm text-slate-400">
                Financial knowledge base and vector indexing
              </p>
            </div>
          </div>

          <button
            onClick={refresh}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm text-white hover:bg-slate-800 disabled:opacity-50"
          >
            <RefreshCw
              size={16}
              className={loading ? "animate-spin" : ""}
            />
            Refresh
          </button>
        </div>

        {/* Loading */}
        {loading && (
          <div className="flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-900 p-4 text-sm text-slate-400">
            <Loader2 className="animate-spin text-teal-400" />
            Loading knowledge base...
          </div>
        )}

        {/* Error */}
        {error && (
          <div
            role="alert"
            className="flex items-center gap-3 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400"
          >
            <AlertCircle size={20} />
            {error}
            {catalogue && " Displaying last successful snapshot."}
          </div>
        )}

        {/* Metrics */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {metrics.map((metric) => (
            <div
              key={metric.label}
              className="rounded-xl border border-slate-800 bg-slate-900 p-5"
            >
              <div className="flex items-center justify-between gap-2">
                <p className="text-sm text-slate-400">
                  {metric.label}
                </p>

                <metric.icon
                  size={20}
                  className="text-teal-400"
                />
              </div>

              <p className="mt-3 text-3xl font-bold text-white">
                {metric.value.toLocaleString()}
              </p>
            </div>
          ))}
        </div>

        {stats && (
          <>
            {/* Indexing coverage */}
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold text-white">
                  Indexing Coverage
                </h2>

                <span className="text-xl font-bold text-teal-400">
                  {coverage.toFixed(2)}%
                </span>
              </div>

              <div className="mt-4 h-3 overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-teal-500"
                  style={{
                    width: `${Math.min(100, coverage)}%`,
                  }}
                />
              </div>

              <p className="mt-3 text-sm text-slate-400">
                {stats.indexed_vectors} indexed vectors
                out of {stats.total_chunks} generated chunks.
              </p>

              <p className="mt-1 text-xs text-slate-500">
                Some non-informative chunks may be
                intentionally excluded from indexing.
              </p>
            </section>

            {/* Vector database */}
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <Database className="text-teal-400" />

                  <h2 className="font-semibold text-white">
                    Vector Database Configuration
                  </h2>
                </div>

                <span
                  className={`rounded-full px-3 py-1 text-xs font-medium ${
                    stats.database_status === "green"
                      ? "bg-emerald-500/10 text-emerald-400"
                      : "bg-amber-500/10 text-amber-400"
                  }`}
                >
                  {stats.database_status === "green"
                    ? "Healthy"
                    : stats.database_status}
                </span>
              </div>

              <div className="mt-5 grid gap-4 sm:grid-cols-2">
                {[
                  ["Database", "Qdrant"],
                  ["Embedding Model", stats.embedding_model],
                  ["Collection", stats.collection_name],
                  ["Distance Metric", stats.distance_metric],
                  ["Storage", formatBytes(stats.storage_bytes)],
                  [
                    "Vector Dimensions",
                    stats.embedding_dimension.toLocaleString(),
                  ],
                ].map(([label, value]) => (
                  <div
                    key={label}
                    className="rounded-lg border border-slate-800 bg-slate-950/50 p-4"
                  >
                    <p className="text-xs text-slate-400">
                      {label}
                    </p>

                    <p className="mt-2 break-all text-sm font-medium text-white">
                      {value}
                    </p>
                  </div>
                ))}
              </div>
            </section>

            {/* Document catalogue */}
            <section className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900">
              <div className="flex flex-wrap items-center justify-between gap-4 p-5">
                <div>
                  <h2 className="font-semibold text-white">
                    Document Catalogue
                  </h2>

                  <p className="mt-1 text-xs text-slate-400">
                    {filteredDocuments.length} of {documents.length} documents
                  </p>
                </div>

                <div className="flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2">
                  <Search
                    size={16}
                    className="text-slate-400"
                  />

                  <input
                    value={search}
                    onChange={(event) =>
                      setSearch(event.target.value)
                    }
                    placeholder="Search documents..."
                    aria-label="Search documents"
                    className="bg-transparent text-sm text-white outline-none placeholder:text-slate-500"
                  />
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full whitespace-nowrap text-left text-sm">
                  <thead className="border-y border-slate-800 bg-slate-950/50 text-xs text-slate-400">
                    <tr>
                      {[
                        "Document",
                        "Type",
                        "Size",
                        "Words",
                        "Chunks",
                        "Indexed",
                        "Status",
                      ].map((heading) => (
                        <th
                          key={heading}
                          scope="col"
                          className="px-5 py-3 font-medium"
                        >
                          {heading}
                        </th>
                      ))}
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-800">
                    {filteredDocuments.map((document) => (
                      <tr
                        key={document.filename}
                        className="hover:bg-slate-800/50"
                      >
                        <td className="px-5 py-4">
                          <div className="flex items-center gap-2">
                            <FileText
                              size={18}
                              className="text-teal-400"
                            />

                            <span className="font-medium text-white">
                              {document.filename}
                            </span>
                          </div>
                        </td>

                        <td className="px-5 py-4 uppercase text-slate-400">
                          {document.file_type}
                        </td>

                        <td className="px-5 py-4 text-slate-400">
                          {formatBytes(document.size_bytes)}
                        </td>

                        <td className="px-5 py-4 text-slate-300">
                          {document.word_count}
                        </td>

                        <td className="px-5 py-4 text-slate-300">
                          {document.chunk_count}
                        </td>

                        <td className="px-5 py-4 text-teal-400">
                          {document.indexed_chunks}
                        </td>

                        <td className="px-5 py-4">
                          <span
                            className={`rounded-full px-2.5 py-1 text-xs ${
                              document.indexed_chunks > 0
                                ? "bg-emerald-500/10 text-emerald-400"
                                : "bg-amber-500/10 text-amber-400"
                            }`}
                          >
                            {document.indexed_chunks === 0
                              ? "Not indexed"
                              : document.indexed_chunks === document.chunk_count
                                ? "Fully indexed"
                                : "Partially indexed"}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>

                {filteredDocuments.length === 0 && (
                  <p className="p-8 text-center text-sm text-slate-400">
                    No matching documents found.
                  </p>
                )}
              </div>
            </section>
          </>
        )}

        {/* Safety notice */}
        <div className="flex items-start gap-3 rounded-xl border border-teal-500/20 bg-teal-500/5 p-4">
          <ShieldCheck
            size={20}
            className="shrink-0 text-teal-400"
          />

          <p className="text-xs leading-6 text-slate-400">
            This knowledge base contains synthetic educational
            financial documents only. Document management is
            currently read-only. Never upload real customer
            financial information or sensitive personal data.
          </p>
        </div>
      </div>
    </AppShell>
  );
}
