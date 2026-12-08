
type Module = {
  id: number;
  title: string;
  description: string;
  icon: string;
};

const modules: Module[] = [
  {
    id: 1,
    title: "Dashboard",
    description: "Monitor business performance and financial insights.",
    icon: "📊",
  },
  {
    id: 2,
    title: "AI Assistant",
    description: "Intelligent financial assistance powered by AI agents.",
    icon: "🤖",
  },
  {
    id: 3,
    title: "Customer Enquiries",
    description: "Manage and automate customer interactions.",
    icon: "💬",
  },
  {
    id: 4,
    title: "Lead Management",
    description: "Track, qualify and manage potential customers.",
    icon: "👥",
  },
  {
    id: 5,
    title: "Document Intelligence",
    description: "Extract and analyze financial document information.",
    icon: "📄",
  },
  {
    id: 6,
    title: "AI Evaluation",
    description: "Monitor AI accuracy, reliability and response quality.",
    icon: "📈",
  },
];

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 text-white">

      {/* Navigation Bar */}
      <header className="border-b border-slate-800">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <h1 className="text-2xl font-bold text-blue-400">
            FinAgent AI
          </h1>

          <span className="text-sm text-slate-400">
            v0.1.0
          </span>
        </div>
      </header>

      {/* Hero Section */}
      <section className="mx-auto max-w-7xl px-6 py-16">
        <p className="mb-4 text-sm font-semibold tracking-widest text-blue-400">
          INTELLIGENT FINTECH AUTOMATION
        </p>

        <h2 className="mb-5 text-4xl font-bold md:text-5xl">
          Welcome to FinAgent AI
        </h2>

        <p className="max-w-3xl text-lg text-slate-400">
          A full-stack Agentic AI platform for financial automation,
          customer assistance, document intelligence and business analytics.
        </p>
      </section>

      {/* Platform Modules */}
      <section className="mx-auto max-w-7xl px-6 pb-16">

        <h2 className="mb-6 text-2xl font-semibold">
          Platform Modules
        </h2>

        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">

          {modules.map((module) => (
            <article
              key={module.id}
              className="rounded-xl border border-slate-800 bg-slate-900 p-6 transition-all hover:border-blue-500 hover:bg-slate-800"
            >
              <span className="text-3xl">
                {module.icon}
              </span>

              <h3 className="mb-3 mt-4 text-xl font-semibold">
                {module.title}
              </h3>

              <p className="text-sm leading-relaxed text-slate-400">
                {module.description}
              </p>

              <p className="mt-5 text-xs font-medium text-blue-400">
                Coming Soon
              </p>
            </article>
          ))}

        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800 py-6 text-center">
        <p className="text-sm text-slate-500">
          FinAgent AI | Powered by Agentic AI
        </p>
      </footer>

    </main>
  );
}
