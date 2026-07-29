"use client";

export default function DocsPage() {
  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between border-b border-slate-800/60 px-4 py-2">
        <div className="text-xs font-semibold tracking-wider text-slate-400 uppercase">
          Platform Documentation
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-8">
        <div className="mx-auto max-w-2xl space-y-8">
          <section>
            <h1 className="text-2xl font-bold text-slate-100 mb-2">Layer8 Platform Docs</h1>
            <p className="text-sm text-slate-400">
              Documentation for the Layer8 AI governance platform.
            </p>
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-slate-200">Architecture</h2>
            <p className="text-sm text-slate-400 leading-relaxed">
              Layer8 is composed of three core services: SALTI (intent classification and reasoning),
              Arkham (adversarial review and policy enforcement), and BEAVE (memory, repair, and resilience).
              The Layer8 Gateway sits at the edge, handling authentication, rate limiting, and request routing.
            </p>
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-slate-200">SALTI Workflows</h2>
            <p className="text-sm text-slate-400 leading-relaxed">
              SALTI processes every user message through preprocessing, intent classification (8 categories),
              entity extraction, mode detection, confidence scoring, knowledge retrieval, and response planning.
            </p>
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-slate-200">Arkham Policies</h2>
            <p className="text-sm text-slate-400 leading-relaxed">
              Arkham reviews all responses for prompt injection, data exfiltration, impersonation,
              financial/legal commitment extraction, and adversarial social engineering.
              Risk scores range from 0.0 to 1.0. Scores below 0.4 trigger human review.
            </p>
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-slate-200">BEAVE Resilience</h2>
            <p className="text-sm text-slate-400 leading-relaxed">
              BEAVE maintains operational memory per session, repairs broken workflows via rollback
              and alternative approaches, and runs a learning cycle after every interaction.
              It includes circuit breakers, graceful degradation, and session recovery patterns.
            </p>
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-slate-200">Authority Levels</h2>
            <div className="space-y-2 text-sm text-slate-400">
              <div className="flex gap-2"><span className="text-slate-600 font-mono w-20">L0</span>Presenter — Explains and answers questions</div>
              <div className="flex gap-2"><span className="text-slate-600 font-mono w-20">L1</span>Concierge — Qualifies visitors, gathers info</div>
              <div className="flex gap-2"><span className="text-slate-600 font-mono w-20">L2</span>Assistant — Drafts materials for approval</div>
              <div className="flex gap-2"><span className="text-slate-600 font-mono w-20">L3</span>Delegate — Schedules, opens records (limited)</div>
              <div className="flex gap-2"><span className="text-slate-600 font-mono w-20">L4</span>Operator — Full autonomy with audit</div>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
