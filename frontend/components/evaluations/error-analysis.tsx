import type { EvaluationResult } from "@/types/api";

export default function ErrorAnalysis({
  results,
}: {
  results: EvaluationResult[];
}) {
  const errors: Record<string, number> = {};

  for (const result of results) {
    if (result.error) {
      errors[result.error] =
        (errors[result.error] ?? 0) + 1;
    }
  }

  const entries = Object.entries(errors).sort(
    (a, b) => b[1] - a[1]
  );

  const totalErrors = entries.reduce(
    (sum, [, count]) => sum + count,
    0
  );

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <h2 className="text-lg font-semibold">
        Execution Error Analysis
      </h2>

      <p className="mt-1 text-sm text-slate-500">
        {totalErrors} cases with recorded execution errors
      </p>

      <div className="mt-5 space-y-5">
        {entries.map(([error, count]) => (
          <div key={error}>
            <div className="mb-2 flex justify-between gap-3 text-sm">
              <span>{error}</span>
              <span className="font-semibold">{count}</span>
            </div>

            <div className="h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
              <div
                className="h-full rounded-full bg-red-500"
                style={{
                  width: `${(count / totalErrors) * 100}%`,
                }}
              />
            </div>
          </div>
        ))}

        {entries.length === 0 && (
          <p className="rounded-lg bg-emerald-500/10 p-4 text-sm text-emerald-500">
            No execution errors recorded in this report.
          </p>
        )}
      </div>
    </section>
  );
}
