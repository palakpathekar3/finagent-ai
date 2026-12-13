import { FileText, Users } from "lucide-react";
import type { AgentResponse } from "@/types/api";

export default function AgentDraft({
  response,
}: {
  response: AgentResponse;
}) {
  const enquiry = response.enquiry_data;
  const lead = response.lead_data;

  const isEnquiry = Object.keys(enquiry).length > 0;
  const isLead = Object.keys(lead).length > 0;

  if (!isEnquiry && !isLead) return null;

  const draft = isEnquiry ? enquiry : lead;
  const product = isEnquiry
    ? enquiry.enquiry_type
    : lead.product_interest;

  const amount = draft.requested_amount;

  const fields = [
    {
      label: "Customer Name",
      value: draft.customer_name || "Not provided",
    },
    {
      label: "Product",
      value: product?.replaceAll("_", " ") || "Not provided",
    },
    {
      label: "Requested Amount",
      value: amount == null
        ? "Not provided"
        : new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 0,
          }).format(amount),
    },
    {
      label: isEnquiry ? "Enquiry Message" : "Notes",
      value: isEnquiry
        ? enquiry.message
        : lead.notes,
    },
  ];

  return (
    <section className="mt-4 rounded-xl border border-amber-500/30 bg-slate-900 p-4">
      <div className="flex items-center gap-2 text-amber-400">
        {isEnquiry ? <FileText size={20} /> : <Users size={20} />}
        <h3 className="font-semibold">
          {isEnquiry ? "Customer Enquiry Draft" : "Lead Draft"}
        </h3>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {fields.map((field) => (
          <div
            key={field.label}
            className="rounded-lg bg-slate-800 p-3"
          >
            <p className="text-xs text-slate-400">
              {field.label}
            </p>
            <p className="mt-1 break-words text-sm text-white">
              {field.value || "Not provided"}
            </p>
          </div>
        ))}
      </div>

      <p className="mt-4 text-sm text-amber-400">
        Draft only. Review the details before manually
        creating a record in the Enquiries or Leads page.
        No database record has been created.
      </p>
    </section>
  );
}
