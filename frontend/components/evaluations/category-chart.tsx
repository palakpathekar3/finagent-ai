"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

import type { EvaluationResult } from "@/types/api";

export default function CategoryChart({
  results,
}: {
  results: EvaluationResult[];
}) {
  const categories: Record<
    string,
    { category: string; passed: number; failed: number }
  > = {};

  for (const result of results) {
    if (!categories[result.category]) {
      categories[result.category] = {
        category: result.category.replaceAll("_", " "),
        passed: 0,
        failed: 0,
      };
    }

    if (result.passed) {
      categories[result.category].passed++;
    } else {
      categories[result.category].failed++;
    }
  }

  const data = Object.values(categories);

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <h2 className="mb-1 text-lg font-semibold">
        Category Performance
      </h2>

      <p className="mb-5 text-sm text-slate-500">
        Passed and failed cases by evaluation category
      </p>

      <div className="h-80 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical">
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="#334155"
              opacity={0.2}
            />

            <XAxis type="number" allowDecimals={false} />

            <YAxis
              type="category"
              dataKey="category"
              width={125}
              tick={{ fontSize: 11 }}
            />

            <Tooltip />
            <Legend />

            <Bar
              dataKey="passed"
              name="Passed"
              stackId="results"
              fill="#10b981"
            />

            <Bar
              dataKey="failed"
              name="Failed"
              stackId="results"
              fill="#ef4444"
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
