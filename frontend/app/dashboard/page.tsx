"use client";

import { useCallback, useEffect, useState } from "react";

import {
  MessageSquare,
  Users,
  Flag,
  IndianRupee,
  RefreshCw,
  AlertCircle,
  Loader2,
} from "lucide-react";

import Link from "next/link";

import AppShell from "@/components/layout/app-shell";
import StatCard from "@/components/dashboard/stat-card";
import LeadChart from "@/components/dashboard/lead-chart";

import { getDashboardData } from "@/lib/api";

import {
  formatCurrency,
  formatDate,
  formatLabel,
} from "@/lib/utils";

type DashboardData = Awaited<
  ReturnType<typeof getDashboardData>
>;

export default function DashboardPage() {
  const [data, setData] =
    useState<DashboardData | null>(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] =
    useState<string | null>(null);

  const [lastUpdated, setLastUpdated] =
    useState<Date | null>(null);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await getDashboardData();

      setData(result);
      setLastUpdated(new Date());
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load dashboard data"
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    getDashboardData()
      .then((result) => {
        if (active) {
          setData(result);
          setLastUpdated(new Date());
        }
      })
      .catch((err) => {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load dashboard data"
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <AppShell>
      <div className="space-y-6">

        {/* Dashboard Heading */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-white">
              Financial Overview
            </h1>

            <p className="mt-2 text-sm text-slate-400">
              Monitor customer enquiries and lead performance.
            </p>

            {lastUpdated && (
              <p className="mt-1 text-xs text-slate-500">
                Last updated:{" "}
                {lastUpdated.toLocaleTimeString()}
              </p>
            )}
          </div>

          <button
            onClick={loadDashboard}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            <RefreshCw
              className={`h-4 w-4 ${
                loading ? "animate-spin" : ""
              }`}
            />
            Refresh Data
          </button>
        </div>

        {/* Loading State */}
        {loading && !data && (
          <div className="flex min-h-80 flex-col items-center justify-center gap-3">
            <Loader2 className="h-8 w-8 animate-spin text-blue-400" />

            <p className="text-sm text-slate-400">
              Loading dashboard data...
            </p>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div
            role="alert"
            className="rounded-xl border border-red-900 bg-red-950/40 p-5"
          >
            <div className="flex items-center gap-3">
              <AlertCircle className="h-5 w-5 text-red-400" />

              <h3 className="font-semibold text-red-300">
                Dashboard connection failed
              </h3>
            </div>

            <p className="mt-2 text-sm text-red-200">
              {error}
            </p>

            <p className="mt-2 text-xs text-slate-400">
              Make sure the FastAPI backend and database
              are running.
            </p>

            {data && (
              <p className="mt-2 text-xs text-amber-300">
                Showing previously loaded data.
              </p>
            )}

            <button
              onClick={loadDashboard}
              disabled={loading}
              className="mt-4 rounded-lg bg-red-800 px-4 py-2 text-sm text-white hover:bg-red-700 disabled:opacity-50"
            >
              Try Again
            </button>
          </div>
        )}

        {data && (
          <>
            {/* Statistics Cards */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

              <StatCard
                title="Total Enquiries"
                value={data.stats.totalEnquiries}
                description="Customer enquiries received"
                icon={MessageSquare}
                color="blue"
              />

              <StatCard
                title="Total Leads"
                value={data.stats.totalLeads}
                description="All registered leads"
                icon={Users}
                color="purple"
              />

              <StatCard
                title="High Priority Leads"
                value={data.stats.highPriorityLeads}
                description="Leads marked for priority follow-up"
                icon={Flag}
                color="orange"
              />

              <StatCard
                title="Requested Amount"
                value={formatCurrency(
                  data.stats.requestedAmount
                )}
                description="Total requested enquiry amount"
                icon={IndianRupee}
                color="green"
              />

            </div>

            {/* Lead Pipeline Chart */}
            <LeadChart data={data.stats.pipeline} />

            {/* Recent Records */}
            <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">

              {/* Recent Leads */}
              <section className="min-w-0 rounded-xl border border-slate-800 bg-slate-900 p-5">

                <div className="mb-5 flex items-center justify-between gap-3">
                  <h2 className="text-lg font-semibold text-white">
                    Recent Leads
                  </h2>

                  <Link
                    href="/leads"
                    className="text-sm text-blue-400 hover:text-blue-300"
                  >
                    View All
                  </Link>
                </div>

                {data.recentLeads.length === 0 ? (
                  <p className="py-8 text-center text-sm text-slate-400">
                    No leads available.
                  </p>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">

                      <thead className="border-b border-slate-800 text-slate-400">
                        <tr>
                          <th className="pb-3 pr-4">Customer</th>
                          <th className="pb-3 pr-4">Priority</th>
                          <th className="pb-3">Status</th>
                        </tr>
                      </thead>

                      <tbody className="divide-y divide-slate-800">
                        {data.recentLeads.map((lead) => (
                          <tr key={lead.lead_id}>

                            <td className="py-4 pr-4">
                              <p className="font-medium text-white">
                                {lead.customer_name}
                              </p>

                              <p className="mt-1 text-xs text-slate-400">
                                {formatLabel(lead.product_interest)}
                              </p>
                            </td>

                            <td className="py-4 pr-4">
                              <span
                                className={`rounded-full px-2 py-1 text-xs ${
                                  lead.priority === "high"
                                    ? "bg-orange-500/10 text-orange-400"
                                    : lead.priority === "medium"
                                    ? "bg-amber-500/10 text-amber-400"
                                    : "bg-slate-700 text-slate-300"
                                }`}
                              >
                                {formatLabel(lead.priority)}
                              </span>
                            </td>

                            <td className="py-4 text-blue-400">
                              {formatLabel(lead.status)}
                            </td>

                          </tr>
                        ))}
                      </tbody>

                    </table>
                  </div>
                )}
              </section>

              {/* Recent Enquiries */}
              <section className="min-w-0 rounded-xl border border-slate-800 bg-slate-900 p-5">

                <div className="mb-5 flex items-center justify-between gap-3">
                  <h2 className="text-lg font-semibold text-white">
                    Recent Enquiries
                  </h2>

                  <Link
                    href="/enquiries"
                    className="text-sm text-blue-400 hover:text-blue-300"
                  >
                    View All
                  </Link>
                </div>

                {data.recentEnquiries.length === 0 ? (
                  <p className="py-8 text-center text-sm text-slate-400">
                    No enquiries available.
                  </p>
                ) : (
                  <div className="divide-y divide-slate-800">

                    {data.recentEnquiries.map((enquiry) => (
                      <article
                        key={enquiry.enquiry_id}
                        className="flex flex-wrap items-center justify-between gap-3 py-4"
                      >
                        <div>
                          <p className="font-medium text-white">
                            {enquiry.customer_name}
                          </p>

                          <p className="mt-1 text-xs text-slate-400">
                            {formatLabel(enquiry.enquiry_type)}
                          </p>

                          <p className="mt-1 text-xs text-slate-500">
                            {formatDate(enquiry.created_at)}
                          </p>
                        </div>

                        <div className="text-right">
                          <p className="font-medium text-emerald-400">
                            {enquiry.requested_amount == null
                              ? "Not specified"
                              : formatCurrency(enquiry.requested_amount)}
                          </p>

                          <p className="mt-1 text-xs text-blue-400">
                            {formatLabel(enquiry.status)}
                          </p>
                        </div>
                      </article>
                    ))}

                  </div>
                )}
              </section>

            </div>

            {/* Demo Workspace Notice */}
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <h2 className="font-semibold text-white">
                Demo Workspace
              </h2>

              <p className="mt-2 text-sm text-slate-400">
                This platform uses synthetic customer data
                for demonstration purposes. Lead priority
                represents follow-up urgency, not creditworthiness.
                AI-assisted financial workflows require human review.
              </p>
            </section>

          </>
        )}

      </div>
    </AppShell>
  );
}
