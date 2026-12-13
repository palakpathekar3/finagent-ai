"use client";

import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Plus, Search, RefreshCw } from "lucide-react";

import AppShell from "@/components/layout/app-shell";
import {
  getEnquiries,
  createEnquiry,
  createLead,
} from "@/lib/api";

import {
  formatCurrency,
  formatDate,
  formatLabel,
} from "@/lib/utils";

import type {
  CustomerEnquiry,
  EnquiryType,
} from "@/types/api";

const enquiryTypes: EnquiryType[] = [
  "personal_loan",
  "home_loan",
  "business_loan",
  "credit_card",
  "general",
];

const initialForm = {
  customer_name: "",
  enquiry_type: "personal_loan" as EnquiryType,
  message: "",
  requested_amount: "",
};

const inputClass =
  "w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none focus:border-blue-500";

export default function EnquiriesPage() {
  const [enquiries, setEnquiries] =
    useState<CustomerEnquiry[]>([]);

  const [form, setForm] = useState(initialForm);
  const [showForm, setShowForm] = useState(false);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const [revision, setRevision] = useState(0);
  const [creatingLead, setCreatingLead] =
    useState<string | null>(null);

  const [createdLeads, setCreatedLeads] =
    useState<string[]>([]);

  useEffect(() => {
    let active = true;

    getEnquiries(page, 10)
      .then((result) => {
        if (!active) return;

        setEnquiries(result.data);
        setTotalPages(result.pagination.total_pages);
        setTotalItems(result.pagination.total_items);
      })
      .catch((err) => {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load enquiries"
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

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      await createEnquiry({
        customer_name: form.customer_name,
        enquiry_type: form.enquiry_type,
        message: form.message,
        requested_amount: form.requested_amount
          ? Number(form.requested_amount)
          : null,
      });

      setSuccess("Customer enquiry created successfully.");
      setForm(initialForm);
      setShowForm(false);
      setPage(1);
      refresh();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to create enquiry"
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleCreateLead(enquiry: CustomerEnquiry) {
    setCreatingLead(enquiry.enquiry_id);
    setError("");
    setSuccess("");

    try {
      await createLead({
        customer_name: enquiry.customer_name,
        product_interest: enquiry.enquiry_type,
        source: "manual",
        requested_amount: enquiry.requested_amount,
        enquiry_id: enquiry.enquiry_id,
        notes: enquiry.message,
      });

      setCreatedLeads((previous) => [
        ...previous,
        enquiry.enquiry_id,
      ]);

      setSuccess("Lead created successfully.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to create lead"
      );
    } finally {
      setCreatingLead(null);
    }
  }

  const filteredEnquiries = enquiries.filter((item) =>
    [
      item.customer_name,
      item.message,
      formatLabel(item.enquiry_type),
      item.status,
    ]
      .join(" ")
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  return (
    <AppShell>
      <div className="space-y-6">

        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold">
              Customer Enquiries
            </h1>

            <p className="mt-2 text-sm text-slate-400">
              Manage customer requests and generate leads.
            </p>
          </div>

          <button
            onClick={() => setShowForm(!showForm)}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-3 text-sm hover:bg-blue-700"
          >
            <Plus className="h-4 w-4" />
            New Enquiry
          </button>
        </div>

        {error && (
          <div role="alert" className="rounded-lg border border-red-800 bg-red-950 p-4 text-red-300">
            {error}
          </div>
        )}

        {success && (
          <div role="status" className="rounded-lg border border-emerald-800 bg-emerald-950 p-4 text-emerald-300">
            {success}
          </div>
        )}

        {showForm && (
          <form
            onSubmit={handleSubmit}
            className="space-y-5 rounded-xl border border-slate-800 bg-slate-900 p-6"
          >
            <h2 className="text-lg font-semibold">
              Create Customer Enquiry
            </h2>

            <div className="grid gap-4 md:grid-cols-2">

              <label className="space-y-2 text-sm text-slate-300">
                <span>Customer Name</span>
                <input
                  required
                  minLength={2}
                  maxLength={100}
                  value={form.customer_name}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      customer_name: e.target.value,
                    })
                  }
                  className={inputClass}
                  placeholder="Enter customer name"
                />
              </label>

              <label className="space-y-2 text-sm text-slate-300">
                <span>Enquiry Type</span>
                <select
                  value={form.enquiry_type}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      enquiry_type: e.target.value as EnquiryType,
                    })
                  }
                  className={inputClass}
                >
                  {enquiryTypes.map((type) => (
                    <option key={type} value={type}>
                      {formatLabel(type)}
                    </option>
                  ))}
                </select>
              </label>

              <label className="space-y-2 text-sm text-slate-300">
                <span>Requested Amount (INR)</span>
                <input
                  type="number"
                  min={1}
                  max={100000000}
                  step={1}
                  value={form.requested_amount}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      requested_amount: e.target.value,
                    })
                  }
                  className={inputClass}
                  placeholder="Optional amount"
                />
              </label>
            </div>

            <label className="block space-y-2 text-sm text-slate-300">
              <span>Customer Message</span>
              <textarea
                required
                minLength={10}
                maxLength={2000}
                rows={4}
                value={form.message}
                onChange={(e) =>
                  setForm({
                    ...form,
                    message: e.target.value,
                  })
                }
                className={inputClass}
                placeholder="Enter customer requirements..."
              />
            </label>

            <div className="flex gap-3">
              <button
                disabled={saving}
                type="submit"
                className="rounded-lg bg-blue-600 px-5 py-3 text-sm disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save Enquiry"}
              </button>

              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="rounded-lg bg-slate-800 px-5 py-3 text-sm"
              >
                Cancel
              </button>
            </div>
          </form>
        )}

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">

          <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-semibold">
                All Enquiries
              </h2>

              <p className="mt-1 text-sm text-slate-400">
                {totalItems} customer records
              </p>
            </div>

            <div className="flex items-center gap-3">
              <div className="relative">
                <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />

                <input
                  aria-label="Search current page"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search current page..."
                  className="rounded-lg border border-slate-700 bg-slate-950 py-2.5 pl-10 pr-3 text-sm outline-none"
                />
              </div>

              <button
                onClick={refresh}
                disabled={loading}
                aria-label="Refresh enquiries"
                className="rounded-lg bg-slate-800 p-3 disabled:opacity-50"
              >
                <RefreshCw className="h-4 w-4" />
              </button>
            </div>
          </div>

          {loading ? (
            <p className="py-10 text-center text-slate-400">
              Loading enquiries...
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-800 text-slate-400">
                  <tr>
                    {[
                      "Customer",
                      "Type",
                      "Amount",
                      "Status",
                      "Date",
                      "Action",
                    ].map((heading) => (
                      <th key={heading} className="p-3">
                        {heading}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-800">
                  {filteredEnquiries.map((item) => (
                    <tr key={item.enquiry_id}>
                      <td className="p-3">
                        <p className="font-medium">
                          {item.customer_name}
                        </p>

                        <p className="mt-1 max-w-64 break-words text-xs text-slate-400">
                          {item.message}
                        </p>
                      </td>

                      <td className="p-3">
                        {formatLabel(item.enquiry_type)}
                      </td>

                      <td className="p-3 text-emerald-400">
                        {item.requested_amount == null
                          ? "Not specified"
                          : formatCurrency(item.requested_amount)}
                      </td>

                      <td className="p-3 text-blue-400">
                        {formatLabel(item.status)}
                      </td>

                      <td className="p-3 text-slate-400">
                        {formatDate(item.created_at)}
                      </td>

                      <td className="p-3">
                        <button
                          disabled={
                            creatingLead !== null ||
                            createdLeads.includes(item.enquiry_id)
                          }
                          onClick={() => handleCreateLead(item)}
                          className="rounded-lg bg-blue-600 px-3 py-2 text-xs disabled:opacity-50"
                        >
                          {createdLeads.includes(item.enquiry_id)
                            ? "Lead Created"
                            : creatingLead === item.enquiry_id
                            ? "Creating..."
                            : "Create Lead"}
                        </button>
                      </td>
                    </tr>
                  ))}

                  {filteredEnquiries.length === 0 && (
                    <tr>
                      <td colSpan={6} className="p-10 text-center text-slate-400">
                        No enquiries found.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}

          <div className="mt-5 flex items-center justify-between border-t border-slate-800 pt-4">
            <button
              disabled={page <= 1 || loading}
              onClick={() => {
                setLoading(true);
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
              disabled={page >= totalPages || loading}
              onClick={() => {
                setLoading(true);
                setPage(page + 1);
              }}
              className="rounded-lg bg-slate-800 px-4 py-2 text-sm disabled:opacity-40"
            >
              Next
            </button>
          </div>

        </section>
      </div>
    </AppShell>
  );
}
