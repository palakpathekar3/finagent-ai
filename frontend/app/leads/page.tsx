"use client";

import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import {
  Search,
  RefreshCw,
  Pencil,
  Users,
} from "lucide-react";

import AppShell from "@/components/layout/app-shell";

import {
  getLeads,
  updateLead,
} from "@/lib/api";

import {
  formatCurrency,
  formatDate,
  formatLabel,
} from "@/lib/utils";

import type {
  Lead,
  LeadStatus,
  LeadPriority,
} from "@/types/api";

const statuses: LeadStatus[] = [
  "new",
  "contacted",
  "qualified",
  "converted",
  "closed",
];

const priorities: LeadPriority[] = [
  "low",
  "medium",
  "high",
];

const inputClass =
  "w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none focus:border-blue-500";

export default function LeadsPage() {
  const [leads, setLeads] = useState<Lead[]>([]);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");

  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const [revision, setRevision] = useState(0);

  const [selectedLead, setSelectedLead] =
    useState<Lead | null>(null);

  const [form, setForm] = useState({
    status: "new" as LeadStatus,
    priority: "medium" as LeadPriority,
    assigned_to: "",
    notes: "",
  });

  useEffect(() => {
    let active = true;

    getLeads(page, 10)
      .then((result) => {
        if (!active) return;

        setLeads(result.data);
        setTotalPages(result.pagination.total_pages);
        setTotalItems(result.pagination.total_items);
      })
      .catch((err) => {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load leads"
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [page, revision]);

  function refresh() {
    setLoading(true);
    setError("");
    setRevision((value) => value + 1);
  }

  function openEdit(lead: Lead) {
    setSelectedLead(lead);
    setError("");
    setSuccess("");

    setForm({
      status: lead.status,
      priority: lead.priority,
      assigned_to: lead.assigned_to ?? "",
      notes: lead.notes ?? "",
    });
  }

  async function handleUpdate(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    if (!selectedLead) return;

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      await updateLead(selectedLead.lead_id, {
        status: form.status,
        priority: form.priority,
        assigned_to: form.assigned_to.trim() || null,
        notes: form.notes.trim() || null,
      });

      setSuccess("Lead updated successfully.");
      setSelectedLead(null);
      refresh();

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to update lead"
      );
    } finally {
      setSaving(false);
    }
  }

  const filteredLeads = leads.filter((lead) => {
    const matchesSearch = [
      lead.customer_name,
      formatLabel(lead.product_interest),
      lead.assigned_to ?? "",
    ]
      .join(" ")
      .toLowerCase()
      .includes(search.toLowerCase());

    const matchesStatus =
      !statusFilter || lead.status === statusFilter;

    const matchesPriority =
      !priorityFilter || lead.priority === priorityFilter;

    return (
      matchesSearch &&
      matchesStatus &&
      matchesPriority
    );
  });

  return (
    <AppShell>
      <div className="space-y-6">

        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold">
              Lead Management
            </h1>

            <p className="mt-2 text-sm text-slate-400">
              Track and manage customer leads.
            </p>
          </div>

          <button
            onClick={refresh}
            disabled={loading || saving}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-3 text-sm disabled:opacity-50"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh Leads
          </button>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <div className="flex items-center gap-4">
            <Users className="h-8 w-8 text-blue-400" />

            <div>
              <p className="text-sm text-slate-400">
                Total Registered Leads
              </p>

              <p className="text-3xl font-bold">
                {totalItems}
              </p>
            </div>
          </div>
        </div>

        {error && (
          <div
            role="alert"
            className="rounded-lg border border-red-800 bg-red-950 p-4 text-red-300"
          >
            {error}
          </div>
        )}

        {success && (
          <div
            role="status"
            className="rounded-lg border border-emerald-800 bg-emerald-950 p-4 text-emerald-300"
          >
            {success}
          </div>
        )}

        {selectedLead && (
          <form
            onSubmit={handleUpdate}
            className="space-y-5 rounded-xl border border-slate-800 bg-slate-900 p-6"
          >
            <h2 className="text-lg font-semibold">
              Edit Lead — {selectedLead.customer_name}
            </h2>

            <div className="grid gap-4 md:grid-cols-2">

              <label className="space-y-2 text-sm">
                <span>Lead Status</span>

                <select
                  value={form.status}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      status: e.target.value as LeadStatus,
                    })
                  }
                  className={inputClass}
                >
                  {statuses.map((status) => (
                    <option key={status} value={status}>
                      {formatLabel(status)}
                    </option>
                  ))}
                </select>
              </label>

              <label className="space-y-2 text-sm">
                <span>Priority</span>

                <select
                  value={form.priority}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      priority: e.target.value as LeadPriority,
                    })
                  }
                  className={inputClass}
                >
                  {priorities.map((priority) => (
                    <option key={priority} value={priority}>
                      {formatLabel(priority)}
                    </option>
                  ))}
                </select>
              </label>

              <label className="space-y-2 text-sm">
                <span>Assigned Agent</span>

                <input
                  minLength={2}
                  maxLength={100}
                  value={form.assigned_to}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      assigned_to: e.target.value,
                    })
                  }
                  className={inputClass}
                  placeholder="Agent name"
                />
              </label>

            </div>

            <label className="block space-y-2 text-sm">
              <span>Lead Notes</span>

              <textarea
                rows={4}
                maxLength={2000}
                value={form.notes}
                onChange={(e) =>
                  setForm({
                    ...form,
                    notes: e.target.value,
                  })
                }
                className={inputClass}
                placeholder="Add follow-up notes..."
              />
            </label>

            <div className="flex gap-3">
              <button
                type="submit"
                disabled={saving}
                className="rounded-lg bg-blue-600 px-5 py-3 text-sm disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save Changes"}
              </button>

              <button
                type="button"
                disabled={saving}
                onClick={() => setSelectedLead(null)}
                className="rounded-lg bg-slate-800 px-5 py-3 text-sm disabled:opacity-50"
              >
                Cancel
              </button>
            </div>
          </form>
        )}

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">

          <h2 className="text-lg font-semibold">
            All Leads
          </h2>

          <div className="my-5 grid gap-3 md:grid-cols-3">

            <div className="relative">
              <Search className="absolute left-3 top-3.5 h-4 w-4 text-slate-400" />

              <input
                aria-label="Search current page"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search current page..."
                className={`${inputClass} pl-10`}
              />
            </div>

            <select
              aria-label="Filter by status"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className={inputClass}
            >
              <option value="">All Statuses</option>

              {statuses.map((status) => (
                <option key={status} value={status}>
                  {formatLabel(status)}
                </option>
              ))}
            </select>

            <select
              aria-label="Filter by priority"
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
              className={inputClass}
            >
              <option value="">All Priorities</option>

              {priorities.map((priority) => (
                <option key={priority} value={priority}>
                  {formatLabel(priority)}
                </option>
              ))}
            </select>

          </div>

          {loading ? (
            <p className="py-10 text-center text-slate-400">
              Loading leads...
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">

                <thead className="border-b border-slate-800 text-slate-400">
                  <tr>
                    {[
                      "Customer",
                      "Amount",
                      "Status",
                      "Priority",
                      "Assigned Agent",
                      "Updated",
                      "Action",
                    ].map((heading) => (
                      <th key={heading} className="p-3">
                        {heading}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-800">
                  {filteredLeads.map((lead) => (
                    <tr key={lead.lead_id}>

                      <td className="p-3">
                        <p className="font-medium">
                          {lead.customer_name}
                        </p>

                        <p className="mt-1 text-xs text-slate-400">
                          {formatLabel(lead.product_interest)}
                        </p>
                      </td>

                      <td className="p-3 text-emerald-400">
                        {lead.requested_amount == null
                          ? "Not specified"
                          : formatCurrency(lead.requested_amount)}
                      </td>

                      <td className="p-3 text-blue-400">
                        {formatLabel(lead.status)}
                      </td>

                      <td className="p-3">
                        <span className={
                          lead.priority === "high"
                            ? "text-orange-400"
                            : lead.priority === "medium"
                            ? "text-amber-400"
                            : "text-slate-400"
                        }>
                          {formatLabel(lead.priority)}
                        </span>
                      </td>

                      <td className="p-3">
                        {lead.assigned_to || "Unassigned"}
                      </td>

                      <td className="p-3 text-slate-400">
                        {formatDate(lead.updated_at)}
                      </td>

                      <td className="p-3">
                        <button
                          disabled={saving}
                          onClick={() => openEdit(lead)}
                          className="flex items-center gap-2 rounded-lg bg-blue-600 px-3 py-2 text-xs disabled:opacity-50"
                        >
                          <Pencil className="h-3 w-3" />
                          Edit Lead
                        </button>
                      </td>

                    </tr>
                  ))}

                  {filteredLeads.length === 0 && (
                    <tr>
                      <td
                        colSpan={7}
                        className="p-10 text-center text-slate-400"
                      >
                        No matching leads found.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}

          <div className="mt-5 flex items-center justify-between border-t border-slate-800 pt-4">

            <button
              disabled={page <= 1 || loading || saving}
              onClick={() => {
                setLoading(true);
                setError("");
                setPage(page - 1);
              }}
              className="rounded-lg bg-slate-800 px-4 py-2 text-sm disabled:opacity-40"
            >
              Previous
            </button>

            <p className="text-sm text-slate-400">
              Page {page} of {Math.max(totalPages, 1)}
            </p>

            <button
              disabled={page >= totalPages || loading || saving}
              onClick={() => {
                setLoading(true);
                setError("");
                setPage(page + 1);
              }}
              className="rounded-lg bg-slate-800 px-4 py-2 text-sm disabled:opacity-40"
            >
              Next
            </button>

          </div>
        </section>

        <p className="text-xs text-slate-500">
          Lead priority represents follow-up urgency,
          not creditworthiness. Qualification is a
          human-reviewed sales workflow stage.
        </p>

      </div>
    </AppShell>
  );
}
