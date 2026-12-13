import AppShell from "@/components/layout/app-shell";

export default function Page() {
  return (
    <AppShell>
      <section className="rounded-xl border border-slate-800 bg-slate-900 p-8">
        <h1 className="text-2xl font-bold text-white">
          Module Under Development
        </h1>

        <p className="mt-3 text-slate-400">
          This module will be available in the next development phase.
        </p>
      </section>
    </AppShell>
  );
}
