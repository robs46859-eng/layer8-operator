"use client";

export default function AdminPage() {
  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between border-b border-slate-800/60 px-4 py-2">
        <div className="text-xs font-semibold tracking-wider text-slate-400 uppercase">
          Settings
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-8">
        <div className="mx-auto max-w-xl space-y-6">
          <section>
            <h1 className="text-2xl font-bold text-slate-100">Admin Settings</h1>
            <p className="text-sm text-slate-400 mt-1">
              Manage avatar behavior, knowledge base, and authority levels.
            </p>
          </section>

          <section className="rounded-lg border border-slate-800 bg-slate-900/40 p-4 space-y-3">
            <h2 className="text-sm font-semibold text-slate-200">Operator Identity</h2>
            <div className="text-xs text-slate-500">Loaded from identity_profile.yaml</div>
            <div className="grid grid-cols-2 gap-3 text-xs">
              <div className="rounded bg-slate-950 p-2 border border-slate-800">
                <span className="text-slate-600">Name</span>
                <div className="text-slate-300 font-medium">Rob</div>
              </div>
              <div className="rounded bg-slate-950 p-2 border border-slate-800">
                <span className="text-slate-600">Role</span>
                <div className="text-slate-300 font-medium">Founder / Architect</div>
              </div>
            </div>
          </section>

          <section className="rounded-lg border border-slate-800 bg-slate-900/40 p-4 space-y-3">
            <h2 className="text-sm font-semibold text-slate-200">Authority Configuration</h2>
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-400">Max authority level for visitors</span>
              <select className="rounded bg-slate-950 border border-slate-700 px-2 py-1 text-slate-300">
                <option value="1">L1 - Concierge</option>
                <option value="2">L2 - Assistant</option>
                <option value="3">L3 - Delegate</option>
              </select>
            </div>
          </section>

          <section className="rounded-lg border border-slate-800 bg-slate-900/40 p-4 space-y-3">
            <h2 className="text-sm font-semibold text-slate-200">Knowledge Documents</h2>
            <div className="space-y-2">
              {[
                { name: "architecture-overview.md", status: "public", approved: true },
                { name: "salti-workflows.md", status: "public", approved: true },
                { name: "arkham-threat-models.md", status: "public", approved: true },
                { name: "beave-resilience.md", status: "public", approved: true },
                { name: "pricing.md", status: "public", approved: true },
                { name: "faq.md", status: "public", approved: true },
                { name: "case-studies.md", status: "public", approved: true },
                { name: "competitor-comparisons.md", status: "public", approved: true },
              ].map((doc) => (
                <div key={doc.name} className="flex items-center justify-between text-xs py-1.5 border-b border-slate-800/40 last:border-0">
                  <span className="text-slate-400 font-mono">{doc.name}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] text-slate-600 uppercase">{doc.status}</span>
                    {doc.approved && <span className="text-emerald-500 text-[10px]">✓ Approved</span>}
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className="rounded-lg border border-slate-800 bg-slate-900/40 p-4 space-y-3">
            <h2 className="text-sm font-semibold text-slate-200">Escalation Settings</h2>
            <div className="text-xs text-slate-500 space-y-2">
              <div className="flex items-center justify-between">
                <span>Contact email</span>
                <span className="text-slate-300">rob@salti8.com</span>
              </div>
              <div className="flex items-center justify-between">
                <span>Auto-escalate on risk</span>
                <span className="text-slate-300">Score &lt; 0.4</span>
              </div>
              <div className="flex items-center justify-between">
                <span>Compact briefing</span>
                <span className="text-emerald-500">Enabled</span>
              </div>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
