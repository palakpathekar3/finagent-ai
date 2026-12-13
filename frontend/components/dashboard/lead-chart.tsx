"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import type { DashboardStats } from "@/types/api";
import { formatLabel } from "@/lib/utils";

interface LeadChartProps {
  data: DashboardStats["pipeline"];
}

export default function LeadChart({
  data,
}: LeadChartProps) {
  const chartData = data.map((item) => ({
    name: formatLabel(item.status),
    count: item.count,
  }));

  const totalLeads = data.reduce(
    (total, item) => total + item.count,
    0
  );

  return (
    <section className="min-w-0 rounded-xl border border-slate-800 bg-slate-900 p-6">
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-white">
          Lead Pipeline
        </h3>

        <p className="mt-1 text-sm text-slate-400">
          Lead distribution across workflow stages
        </p>
      </div>

      {totalLeads === 0 ? (
        <div className="flex h-[300px] items-center justify-center text-sm text-slate-400">
          No leads available yet.
        </div>
      ) : (
        <div className="h-[300px] w-full min-w-0">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={chartData}
              margin={{
                top: 10,
                right: 10,
                left: -20,
                bottom: 10,
              }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#334155"
                vertical={false}
              />

              <XAxis
                dataKey="name"
                stroke="#94a3b8"
                fontSize={12}
                tickLine={false}
                axisLine={false}
              />

              <YAxis
                stroke="#94a3b8"
                fontSize={12}
                allowDecimals={false}
                tickLine={false}
                axisLine={false}
              />

              <Tooltip
                cursor={{ fill: "#1e293b" }}
                contentStyle={{
                  backgroundColor: "#0f172a",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  color: "#f8fafc",
                }}
                labelStyle={{
                  color: "#f8fafc",
                }}
                itemStyle={{
                  color: "#60a5fa",
                }}
              />

              <Bar
                dataKey="count"
                name="Leads"
                fill="#3b82f6"
                radius={[6, 6, 0, 0]}
                maxBarSize={60}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}
