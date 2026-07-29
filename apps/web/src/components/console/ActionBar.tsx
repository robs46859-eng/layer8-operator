"use client";

import { useState } from "react";

export function ActionBar() {
  const [requested, setRequested] = useState<string | null>(null);

  const actions = [
    { id: "diagram", label: "Request Diagram", icon: "◈" },
    { id: "assessment", label: "Get Assessment", icon: "◉" },
    { id: "meeting", label: "Book Meeting", icon: "◐" },
  ];

  const handleAction = (id: string) => {
    setRequested(id);
    setTimeout(() => setRequested(null), 2000);
  };

  return (
    <div className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-950/90 px-4 py-3">
      {actions.map((a) => (
        <button
          key={a.id}
          onClick={() => handleAction(a.id)}
          className="flex items-center gap-1.5 rounded px-3 py-1.5 text-xs font-medium text-slate-300 border border-slate-700 bg-slate-900 hover:bg-slate-800 hover:text-slate-100 transition-colors"
        >
          <span className="text-slate-500">{a.icon}</span>
          {requested === a.id ? "Request sent..." : a.label}
        </button>
      ))}
    </div>
  );
}
