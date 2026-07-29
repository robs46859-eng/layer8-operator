"use client";

import { useEffect, useRef, useState, useCallback } from "react";

interface ConsoleIndicatorProps {
  label: string;
  stage: "idle" | "active" | "complete" | "warning";
  detail?: string;
}

function ConsoleIndicator({ label, stage, detail }: ConsoleIndicatorProps) {
  const colors = {
    idle: { dot: "#334155", text: "text-slate-600" },
    active: { dot: "#3b82f6", text: "text-blue-300" },
    complete: { dot: "#10b981", text: "text-emerald-300" },
    warning: { dot: "#f59e0b", text: "text-amber-300" },
  };
  const c = colors[stage];

  return (
    <div className="flex items-center gap-2 text-[11px] font-mono">
      <span
        className={`inline-block h-1.5 w-1.5 rounded-full transition-all duration-300 ${
          stage === "active" ? "animate-pulse scale-125" : ""
        }`}
        style={{ backgroundColor: c.dot, boxShadow: stage === "active" ? `0 0 6px ${c.dot}` : "none" }}
      />
      <span className={c.text}>{label}</span>
      {detail && <span className="text-slate-700">{detail}</span>}
    </div>
  );
}

export function OperationalConsole() {
  const [stages, setStages] = useState<Record<string, ConsoleIndicatorProps["stage"]>>({
    SALTI: "idle",
    ARKHAM: "idle",
    BEAVE: "idle",
    LAYER8: "complete",
  });
  const [services, setServices] = useState(3);
  const [mode, setMode] = useState<string>("concierge");
  const [authority, setAuthority] = useState<number>(1);
  const [latency, setLatency] = useState<number>(0);
  const wsRef = useRef<WebSocket | null>(null);
  const startTimeRef = useRef<number>(0);

  const updateStage = useCallback((name: string, stage: ConsoleIndicatorProps["stage"]) => {
    setStages((prev) => ({ ...prev, [name]: stage }));
  }, []);

  useEffect(() => {
    const connect = () => {
      const ws = new WebSocket(
        `${process.env.NEXT_PUBLIC_API_WS_URL || "ws://localhost:8000"}/ws/chat?user_id=demo&session_id=demo-session&authority=1&mode=concierge`
      );
      wsRef.current = ws;

      ws.onopen = () => {
        updateStage("LAYER8", "complete");
        setServices(4);
      };

      ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);

        if (msg.type === "status") {
          startTimeRef.current = startTimeRef.current || performance.now();
          const stageMap: Record<string, string> = {
            classifying: "SALTI",
            retrieving: "SALTI",
            planning: "SALTI",
            reviewing: "ARKHAM",
            responding: "BEAVE",
          };
          const name = stageMap[msg.stage];
          if (name) {
            setStages((prev) => ({
              SALTI: name === "SALTI" ? "active" : prev.SALTI === "active" ? "complete" : prev.SALTI,
              ARKHAM: name === "ARKHAM" ? "active" : prev.ARKHAM,
              BEAVE: name === "BEAVE" ? "active" : prev.BEAVE,
              LAYER8: "complete",
            }));
          }
        }

        if (msg.type === "done") {
          setStages({ SALTI: "complete", ARKHAM: "complete", BEAVE: "complete", LAYER8: "complete" });
          setLatency(Math.round(performance.now() - startTimeRef.current));
          startTimeRef.current = 0;
        }

        if (msg.type === "risk") {
          if (msg.data?.requires_human_review) {
            updateStage("ARKHAM", "warning");
          }
        }

        if (msg.type === "intent") {
          if (msg.data?.mode) setMode(msg.data.mode);
        }
      };

      ws.onclose = () => {
        updateStage("LAYER8", "idle");
        setServices(3);
        setTimeout(connect, 3000);
      };
    };

    connect();
    return () => wsRef.current?.close();
  }, [updateStage]);

  // Heartbeat latency display
  useEffect(() => {
    const interval = setInterval(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        const t0 = performance.now();
        wsRef.current.send(JSON.stringify({ type: "ping", timestamp: t0 }));
      }
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex flex-col gap-2 rounded-lg border border-slate-800/80 bg-slate-950/95 px-4 py-3 backdrop-blur">
      <div className="flex items-center justify-between">
        <span className="text-[9px] font-bold tracking-[0.2em] text-slate-600 uppercase">
          Operational Console
        </span>
        <span className="text-[9px] text-slate-700 font-mono">L8 v0.2.0</span>
      </div>

      <div className="grid grid-cols-2 gap-x-6 gap-y-1.5">
        <ConsoleIndicator label="SALTI" stage={stages.SALTI} detail={stages.SALTI === "active" ? "Reasoning" : ""} />
        <ConsoleIndicator label="ARKHAM" stage={stages.ARKHAM} detail={stages.ARKHAM === "warning" ? "FLAGGED" : "Policy"} />
        <ConsoleIndicator label="BEAVE" stage={stages.BEAVE} detail={stages.BEAVE === "active" ? "Recording" : "Memory"} />
        <ConsoleIndicator label="LAYER8" stage={stages.LAYER8} detail={`${services} svc`} />
      </div>

      <div className="border-t border-slate-800/60 pt-1.5">
        <div className="flex items-center justify-between text-[9px] text-slate-600 font-mono">
          <span>
            MODE <span className="text-slate-300 uppercase">{mode}</span>
          </span>
          <span>
            AUTH <span className="text-slate-300">L{authority}</span>
          </span>
          {latency > 0 && (
            <span>
              RTT <span className="text-emerald-400">{latency}ms</span>
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
