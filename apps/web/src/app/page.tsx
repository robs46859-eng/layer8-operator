"use client";

import Link from "next/link";
import { useEffect, useRef } from "react";

function HeroGrid() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const resize = () => {
      const dpr = window.devicePixelRatio || 1;
      canvas.width = canvas.offsetWidth * dpr;
      canvas.height = canvas.offsetHeight * dpr;
      ctx.scale(dpr, dpr);
    };

    resize();
    window.addEventListener("resize", resize);

    let frame = 0;
    let anim: number;

    const draw = () => {
      const w = canvas.offsetWidth;
      const h = canvas.offsetHeight;
      ctx.clearRect(0, 0, w, h);

      const cols = 24;
      const rows = 16;
      const cellW = w / cols;
      const cellH = h / rows;

      for (let y = 0; y < rows; y++) {
        for (let x = 0; x < cols; x++) {
          const cx = x * cellW + cellW / 2;
          const cy = y * cellH + cellH / 2;
          const dist = Math.sqrt((cx - w / 2) ** 2 + (cy - h / 2) ** 2);
          const maxDist = Math.sqrt((w / 2) ** 2 + (h / 2) ** 2);
          const norm = dist / maxDist;
          const pulse = Math.sin(frame * 0.03 + norm * 6) * 0.5 + 0.5;
          const alpha = (1 - norm) * pulse * 0.3;

          ctx.fillStyle = `rgba(100, 116, 139, ${alpha})`;
          ctx.fillRect(x * cellW + 1, y * cellH + 1, cellW - 2, cellH - 2);
        }
      }

      frame++;
      anim = requestAnimationFrame(draw);
    };

    draw();

    return () => {
      cancelAnimationFrame(anim);
      window.removeEventListener("resize", resize);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className="absolute inset-0 h-full w-full"
      style={{ opacity: 0.4 }}
    />
  );
}

export default function HomePage() {
  return (
    <main className="relative flex min-h-screen flex-col bg-[#050508] text-slate-100">
      {/* Hero */}
      <section className="relative flex flex-1 flex-col items-center justify-center overflow-hidden px-4 py-24">
        <HeroGrid />
        <div className="relative z-10 max-w-3xl text-center">
          <div className="mb-6 inline-flex items-center rounded-full border border-slate-700 bg-slate-900/50 px-4 py-1.5 text-xs font-medium text-slate-300 backdrop-blur">
            Layer8 Operator — AI-Native Governance
          </div>
          <h1 className="mb-6 text-5xl font-extrabold tracking-tight sm:text-7xl">
            Your AI agent.
            <br />
            <span className="bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent">
              Governed. Audited. Resilient.
            </span>
          </h1>
          <p className="mx-auto mb-10 max-w-xl text-lg text-slate-400">
            Meet the Layer8 Operator — an autonomous AI representative built on
            SALTI reasoning, Arkham adversarial review, and BEAVE self-repair.
            Not a chatbot. A live governance demonstration.
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link
              href="/(platform)/avatar"
              className="inline-flex items-center justify-center rounded-lg bg-blue-600 px-6 py-3 text-sm font-semibold text-white transition hover:bg-blue-500 shadow-lg shadow-blue-900/30"
            >
              Talk to the Operator
            </Link>
            <a
              href="#how-it-works"
              className="inline-flex items-center justify-center rounded-lg border border-slate-700 bg-transparent px-6 py-3 text-sm font-semibold text-slate-300 transition hover:border-slate-500 hover:text-white"
            >
              See How It Works
            </a>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="border-t border-slate-800/60 bg-[#050508] px-4 py-24">
        <div className="mx-auto max-w-5xl">
          <h2 className="mb-12 text-center text-3xl font-bold tracking-tight text-slate-100">
            How the Operator works
          </h2>
          <div className="grid gap-8 md:grid-cols-3">
            {[
              {
                step: "01",
                title: "SALTI Understands",
                desc: "Intent classification, context retrieval, and reasoning. The Operator knows what you want and why.",
              },
              {
                step: "02",
                title: "Arkham Reviews",
                desc: "Every response is adversarially tested. Policy enforcement, risk scoring, and manipulation detection.",
              },
              {
                step: "03",
                title: "BEAVE Learns",
                desc: "Operational memory, workflow repair, and continuous improvement. It gets better with every interaction.",
              },
            ].map((item) => (
              <div key={item.title} className="relative rounded-xl border border-slate-800 bg-slate-900/40 p-6">
                <span className="absolute -top-3 left-4 rounded bg-slate-800 px-2 py-0.5 text-[10px] font-mono text-slate-400">
                  {item.step}
                </span>
                <h3 className="mb-2 mt-2 text-lg font-semibold text-slate-100">{item.title}</h3>
                <p className="text-sm leading-relaxed text-slate-400">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="border-t border-slate-800/60 bg-[#050508] px-4 py-24">
        <div className="mx-auto max-w-6xl">
          <h2 className="mb-4 text-center text-3xl font-bold tracking-tight text-slate-100">
            Platform capabilities
          </h2>
          <p className="mb-12 text-center text-slate-400">
            Everything you need to deploy governed AI agents at scale.
          </p>
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {[
              {
                title: "SALTI Reasoning",
                desc: "Intent classification, knowledge retrieval, and response planning with structured output parsing.",
              },
              {
                title: "Arkham Policy Engine",
                desc: "Adversarial review, risk scoring, permission checks, and automatic escalation for sensitive topics.",
              },
              {
                title: "BEAVE Resilience",
                desc: "Operational memory, workflow repair, circuit breakers, and graceful degradation patterns.",
              },
              {
                title: "Animated Avatar",
                desc: "Real-time 3D human avatar with emotional states, lip sync, and an operational console UI.",
              },
              {
                title: "Authority Levels",
                desc: "5 levels of autonomy from read-only presenter to full operator, enforced by policy.",
              },
              {
                title: "Complete Audit Trail",
                desc: "Every action creates an immutable event. Know exactly what your agents did and why.",
              },
            ].map((f) => (
              <div
                key={f.title}
                className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 transition hover:border-blue-800/50 hover:bg-slate-900/60"
              >
                <h3 className="mb-2 text-lg font-semibold text-slate-100">{f.title}</h3>
                <p className="text-sm leading-relaxed text-slate-400">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Modes */}
      <section className="border-t border-slate-800/60 bg-[#050508] px-4 py-24">
        <div className="mx-auto max-w-5xl">
          <h2 className="mb-12 text-center text-3xl font-bold tracking-tight text-slate-100">
            Six operating modes. One consistent identity.
          </h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[
              { name: "Founder", desc: "Vision, mission, and market positioning" },
              { name: "Architect", desc: "Technical design and system integration" },
              { name: "Sales Engineer", desc: "Discovery, qualification, solution mapping" },
              { name: "Demonstration", desc: "Self-explanation of reasoning and governance" },
              { name: "Support", desc: "Troubleshooting and documentation" },
              { name: "Red-team", desc: "Safe adversarial testing showcase" },
            ].map((m) => (
              <div
                key={m.name}
                className="flex items-center gap-3 rounded-lg border border-slate-800 bg-slate-900/30 px-4 py-3"
              >
                <div className="h-2 w-2 rounded-full bg-blue-500" />
                <div>
                  <span className="text-sm font-medium text-slate-200">{m.name}</span>
                  <p className="text-xs text-slate-500">{m.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="border-t border-slate-800/60 bg-[#050508] px-4 py-24">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-slate-100">
            Ready to meet the Operator?
          </h2>
          <p className="mb-8 text-slate-400">
            Launch the console to interact with the Layer8 Operator. Watch SALTI reason,
            Arkham review, and BEAVE learn — in real time.
          </p>
          <Link
            href="/(platform)/avatar"
            className="inline-flex items-center justify-center rounded-lg bg-blue-600 px-8 py-3 text-sm font-semibold text-white transition hover:bg-blue-500 shadow-lg shadow-blue-900/30"
          >
            Launch Console
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800/60 bg-[#050508] px-4 py-8 text-center text-xs text-slate-600">
        &copy; {new Date().getFullYear()} salti8.com — Built by Rob. Governed by Layer8.
      </footer>
    </main>
  );
}
