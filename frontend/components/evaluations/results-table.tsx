"use client";

import { useState } from "react";
import type { EvaluationResult } from "@/types/api";

export default function ResultsTable({
  results,
}: {
  results: EvaluationResult[];
}) {
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("all");
  const [category, setCategory] = useState("all");

  const categories = [
    ...new Set(results.map((result) => result.category)),
  ];

  const filtered = results.filter((result) => {
    const query = search.trim().toLowerCase();

    const matchesSearch = [
      result.case_id,
      result.category,
      result.actual_intent ?? "",
      result.expected_intent ?? "",
      result.error ?? "",
      ...result.failures,
    ].some((value) =>
      value.toLowerCase().includes(query)
    );

    const matchesStatus =
      status === "all" ||
      (status === "passed" && result.passed) ||
      (status === "failed" && !result.passed);

    const matchesCategory =
      category === "all" ||
      result.category === category;

    return (
      matchesSearch &&
      matchesStatus &&
      matchesCategory
    );
  });

  const inputClass =
    "rounded-lg border border-slate-300 bg-transparent px-3 py-2 text-sm dark:border-slate-700";

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <h2 className="text-lg font-semibold">
        Evaluation Test Results
      </h2>

      <p className="mt-1 text-sm text-slate-500">
        Showing {filtered.length} of {results.length} cases
      </p>

      <div className="my-5 flex flex-wrap gap-3">
        <input
          className={inputClass}
          aria-label="Search evaluation cases"
          placeholder="Search test cases..."
          value={search}
          onChange={(event) =>
            setSearch(event.target.value)
          }
        />

        <select
          className={inputClass}
          aria-label="Filter by status"
          value={status}
          onChange={(event) =>
            setStatus(event.target.value)
          }
        >
          <option value="all">All statuses</option>
          <option value="passed">Passed</option>
          <option value="failed">Failed</option>
        </select>

        <select
          className={inputClass}
          aria-label="Filter by category"
          value={category}
          onChange={(event) =>
            setCategory(event.target.value)
          }
        >
          <option value="all">All categories</option>

          {categories.map((item) => (
            <option key={item} value={item}>
              {item.replaceAll("_", " ")}
            </option>
          ))}
        </select>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 text-slate-500 dark:border-slate-700">
            <tr>
              {[
                "Case ID",
                "Category",
                "Status",
                "Expected Intent",
                "Actual Intent",
                "Latency",
                "Tokens",
                "Details",
              ].map((heading) => (
                <th
                  key={heading}
                  className="whitespace-nowrap p-3"
                >
                  {heading}
                </th>
              ))}
            </tr>
          </thead>

          <tbody>
            {filtered.map((result) => (
              <tr
                key={result.case_id}
                className="border-b border-slate-100 dark:border-slate-800"
              >
                <td className="p-3 font-mono">
                  {result.case_id}
                </td>

                <td className="p-3 capitalize">
                  {result.category.replaceAll("_", " ")}
                </td>

                <td className="p-3">
                  <span
                    className={
                      result.passed
                        ? "rounded-full bg-emerald-500/10 px-3 py-1 text-emerald-500"
                        : "rounded-full bg-red-500/10 px-3 py-1 text-red-500"
                    }
                  >
                    {result.passed ? "PASS" : "FAIL"}
                  </span>
                </td>

                <td className="p-3">
                  {result.expected_intent ?? "N/A"}
                </td>

                <td className="p-3">
                  {result.actual_intent ?? "N/A"}
                </td>

                <td className="whitespace-nowrap p-3">
                  {result.latency_ms.toFixed(2)} ms
                </td>

                <td className="p-3">
                  {result.total_tokens.toLocaleString()}
                </td>

                <td className="min-w-40 p-3">
                  <details>
                    <summary className="cursor-pointer text-blue-500">
                      View checks
                    </summary>

                    <div className="mt-2 space-y-1 text-xs">
                      {Object.entries(result.checks).map(
                        ([name, passed]) => (
                          <p
                            key={name}
                            className={
                              passed
                                ? "text-emerald-500"
                                : "text-red-500"
                            }
                          >
                            {passed ? "PASS" : "FAIL"}: {name}
                          </p>
                        )
                      )}

                      {result.error && (
                        <p className="mt-2 text-red-500">
                          {result.error}
                        </p>
                      )}
                    </div>
                  </details>
                </td>
              </tr>
            ))}

            {filtered.length === 0 && (
              <tr>
                <td
                  colSpan={8}
                  className="p-8 text-center text-slate-500"
                >
                  No matching test cases.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
