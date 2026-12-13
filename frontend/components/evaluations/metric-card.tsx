interface MetricCardProps {
  title: string;
  value: string | number;
  description?: string;
  status?: "success" | "warning" | "danger" | "neutral";
}

export default function MetricCard({
  title,
  value,
  description,
  status = "neutral",
}: MetricCardProps) {
  const colors = {
    success: "text-emerald-500",
    warning: "text-amber-500",
    danger: "text-red-500",
    neutral: "text-slate-900 dark:text-white",
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <p className="text-sm text-slate-500 dark:text-slate-400">
        {title}
      </p>

      <h3 className={`mt-2 text-3xl font-bold ${colors[status]}`}>
        {value}
      </h3>

      {description && (
        <p className="mt-2 text-xs text-slate-500">
          {description}
        </p>
      )}
    </div>
  );
}
