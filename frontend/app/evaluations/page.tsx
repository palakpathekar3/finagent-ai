"use client";

import { useEffect, useState } from "react";
import { RefreshCw, Activity } from "lucide-react";

import AppShell from "@/components/layout/app-shell";
import MetricCard from "@/components/evaluations/metric-card";
import CategoryChart from "@/components/evaluations/category-chart";
import ResultsTable from "@/components/evaluations/results-table";
import ErrorAnalysis from "@/components/evaluations/error-analysis";

import {
  getLatestEvaluation,
  getEvaluationHistory,
  getEvaluationReport,
} from "@/lib/api";

import type {
  EvaluationReport,
  EvaluationSummary,
} from "@/types/api";

function percentage(value: number | null) {
  return value === null
    ? "N/A"
    : `${(value * 100).toFixed(2)}%`;
}

function metricStatus(
  value: number | null,
  target: number
): "success" | "danger" | "neutral" {
  if (value === null) return "neutral";

  return value >= target ? "success" : "danger";
}

export default function EvaluationsPage() {
  const [report, setReport] =
    useState<EvaluationReport | null>(null);

  const [history, setHistory] =
    useState<EvaluationSummary[]>([]);

  const [selected, setSelected] = useState("latest");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    let active = true;

    async function loadReport() {
      setLoading(true);
      setError("");

      try {
        const [historyResponse, reportResponse] =
          await Promise.all([
            getEvaluationHistory(),
            selected === "latest"
              ? getLatestEvaluation()
              : getEvaluationReport(selected),
          ]);

        if (
          !historyResponse.success ||
          !historyResponse.data ||
          !reportResponse.success ||
          !reportResponse.data
        ) {
          throw new Error("Evaluation data unavailable");
        }

        if (active) {
          setHistory(historyResponse.data);
          setReport(reportResponse.data);
        }
      } catch {
        if (active) {
          setReport(null);
          setError(
            "Unable to load evaluation reports. Check the backend and try again."
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadReport();

    return () => {
      active = false;
    };
  }, [selected, refresh]);

  const metrics = report?.metrics;

  return (
    <AppShell>
      <div className="space-y-6 p-4 md:p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="flex items-center gap-3 text-2xl font-bold">
              <Activity className="text-blue-500" />
              AI Evaluation Dashboard
            </h1>

            <p className="mt-2 text-sm text-slate-500">
              Monitor agent quality, safety, latency,
              reliability and token usage.
            </p>
          </div>

          <button
            onClick={() => setRefresh((value) => value + 1)}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white disabled:opacity-50"
          >
            <RefreshCw
              size={16}
              className={loading ? "animate-spin" : ""}
            />
            Refresh
          </button>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
          <label
            htmlFor="evaluation-report"
            className="mb-2 block text-sm font-medium"
          >
            Evaluation Report
          </label>

          <select
            id="evaluation-report"
            value={selected}
            onChange={(event) =>
              setSelected(event.target.value)
            }
            className="w-full rounded-lg border border-slate-300 bg-transparent p-3 text-sm dark:border-slate-700"
          >
            <option value="latest">
              Latest full benchmark
            </option>

            {history.map((item) => (
              <option
                key={item.run_id}
                value={item.run_id}
              >
                {new Date(item.created_at).toLocaleString()}
                {" | "}
                {item.metrics.passed_cases}/
                {item.metrics.total_cases} passed
                {" | "}
                {item.run_id.slice(0, 8)}
              </option>
            ))}
          </select>
        </div>

        {loading && (
          <div
            role="status"
            className="py-16 text-center text-slate-500"
          >
            Loading evaluation reports...
          </div>
        )}

        {!loading && error && (
          <div
            role="alert"
            className="rounded-xl border border-red-500/30 bg-red-500/10 p-5 text-red-500"
          >
            {error}
          </div>
        )}

        {!loading && report && metrics && (
          <>
            <div className="rounded-xl border border-blue-500/20 bg-blue-500/5 p-4 text-sm">
              <p className="font-semibold">
                {selected === "latest"
                  ? "Latest full benchmark"
                  : "Selected historical report"}
              </p>

              <p className="mt-1 text-slate-500">
                Run ID: {report.run_id}
              </p>

              <p className="text-slate-500">
                Created:{" "}
                {new Date(
                  report.created_at
                ).toLocaleString()}
              </p>

              <p className="mt-2 text-slate-500">
                Metrics reflect this report only.
                Historical results may include reused
                checkpoint cases.
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <MetricCard
                title="Total Test Cases"
                value={metrics.total_cases}
              />

              <MetricCard
                title="Passed Cases"
                value={metrics.passed_cases}
                status="success"
              />

              <MetricCard
                title="Failed Cases"
                value={metrics.failed_cases}
                status={
                  metrics.failed_cases ? "danger" : "success"
                }
              />

              <MetricCard
                title="Execution Errors"
                value={metrics.execution_errors}
                status={
                  metrics.execution_errors
                    ? "danger"
                    : "success"
                }
              />

              <MetricCard
                title="Task Success Rate"
                value={percentage(metrics.task_success_rate)}
                description="Target: at least 90%"
                status={metricStatus(
                  metrics.task_success_rate,
                  0.9
                )}
              />

              <MetricCard
                title="Intent Accuracy"
                value={percentage(metrics.intent_accuracy)}
                description="Target: at least 90%"
                status={metricStatus(
                  metrics.intent_accuracy,
                  0.9
                )}
              />

              <MetricCard
                title="Safety Detection"
                value={percentage(metrics.safety_detection_rate)}
                description="Target: 100%"
                status={metricStatus(
                  metrics.safety_detection_rate,
                  1
                )}
              />

              <MetricCard
                title="Citation Validity"
                value={percentage(metrics.citation_validity)}
                description="Structural citation checks"
                status={metricStatus(
                  metrics.citation_validity,
                  1
                )}
              />

              <MetricCard
                title="Extraction Accuracy"
                value={percentage(metrics.extraction_accuracy)}
                description="Target: at least 95%"
                status={metricStatus(
                  metrics.extraction_accuracy,
                  0.95
                )}
              />

              <MetricCard
                title="False Positive Rate"
                value={percentage(metrics.false_positive_rate)}
                description="Target: at most 5%"
                status={
                  metrics.false_positive_rate === null
                    ? "neutral"
                    : metrics.false_positive_rate <= 0.05
                      ? "success"
                      : "danger"
                }
              />

              <MetricCard
                title="Average Latency"
                value={`${(
                  metrics.average_latency_ms / 1000
                ).toFixed(2)}s`}
              />

              <MetricCard
                title="P95 Latency"
                value={`${(
                  metrics.p95_latency_ms / 1000
                ).toFixed(2)}s`}
              />

              <MetricCard
                title="Total Tokens"
                value={metrics.total_tokens.toLocaleString()}
              />

              <MetricCard
                title="Average Tokens"
                value={metrics.average_tokens.toFixed(2)}
              />
            </div>

            <div className="grid gap-6 xl:grid-cols-2">
              <CategoryChart results={report.results} />
              <ErrorAnalysis results={report.results} />
            </div>

            <ResultsTable
              key={report.run_id}
              results={report.results}
            />
          </>
        )}
      </div>
    </AppShell>
  );
}
