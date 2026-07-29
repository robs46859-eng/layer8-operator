"use client";

import { useState } from "react";

const MODES = [
  { id: "founder", label: "Founder", desc: "Vision, mission, market positioning" },
  { id: "architect", label: "Architect", desc: "Technical design and integration" },
  { id: "sales_engineer", label: "Sales Engineer", desc: "Discovery and solution mapping" },
  { id: "demonstration", label: "Demonstration", desc: "Explains its own reasoning and governance" },
  { id: "support", label: "Support", desc: "Troubleshooting and documentation" },
  { id: "red_team", label: "Red-team", desc: "Safely demonstrates Arkham testing" },
];

interface ModeSelectorProps {
  onModeChange?: (mode: string) => void;
}

export function ModeSelector({ onModeChange }: ModeSelectorProps) {
  const [active, setActive] = useState("sales_engineer");

  return (
    <div className="flex flex-col gap-2 rounded-lg border border-slate-800/80 bg-slate-950/95 px-3 py-2.5 backdrop-blur">
      <span className="text-[9px] font-bold tracking-[0.2em] text-slate-600 uppercase">
        Operating Mode
      </span>
      <div className="flex flex-wrap gap-1">
        {MODES.map((m) => (
          <button
            key={m.id}
            onClick={() => {
              setActive(m.id);
              onModeChange?.(m.id);
            }}
            className={`rounded px-2 py-[3px] text-[10px] font-medium transition-all ${
              active === m.id
                ? "bg-blue-600/20 text-blue-300 border border-blue-700/50 shadow-[0_0_8px_rgba(59,130,246,0.15)]"
                : "bg-slate-900 text-slate-500 border border-slate-800 hover:text-slate-300 hover:border-slate-700"
            }`}
            title={m.desc}
          >
            {m.label}
          </button>
        ))}
      </div>
    </div>
  );
}
