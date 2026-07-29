"use client";

import { useEffect, useState } from "react";

function Indicator({
  label,
  active,
  color,
}: {
  label: string;
  active: boolean;
  color: string;
}) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <span
        className="inline-block h-2 w-2 rounded-full"
        style={{ backgroundColor: active ? color : "#334155" }}
      />
      <span className={active ? "text-slate-200" : "text-slate-500"}>
        {label}
      </span>
    </div>
  );
}

export function StatusIndicators() {
  const [connected, setConnected] = useState(false);
  const [systemReady, setSystemReady] = useState(true);

  useEffect(() => {
    const t = setTimeout(() => setConnected(true), 1200);
    return () => clearTimeout(t);
  }, []);

  return (
    <div className="flex items-center gap-4">
      <Indicator label="WS" active={connected} color="#10b981" />
      <Indicator label="SYS" active={systemReady} color="#3b82f6" />
      <Indicator label="GPU" active={systemReady} color="#f59e0b" />
    </div>
  );
}
