"use client";

import dynamic from "next/dynamic";
import { useState } from "react";
import { OperationalConsole } from "@/components/console/OperationalConsole";
import { ChatPanel } from "@/components/console/ChatPanel";
import { ModeSelector } from "@/components/console/ModeSelector";
import { ActionBar } from "@/components/console/ActionBar";

const AvatarScene = dynamic(
  () =>
    import("@/components/avatar/AvatarScene").then((mod) => mod.AvatarScene),
  { ssr: false }
);

export default function AvatarPage() {
  const [expression, setExpression] = useState<"neutral" | "happy" | "focused" | "alert">("neutral");
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isThinking, setIsThinking] = useState(false);

  return (
    <div className="flex h-[calc(100vh-3rem)] flex-col lg:flex-row">
      {/* Left: Avatar + Console overlays */}
      <div className="relative flex-1 flex flex-col min-h-0">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-800/60 px-4 py-2 bg-slate-950/90 z-10 backdrop-blur">
          <div className="flex items-center gap-3">
            <div className="h-2 w-2 rounded-full bg-blue-500 animate-pulse" />
            <span className="text-xs font-semibold tracking-wider text-slate-300 uppercase">
              Layer8 Operator
            </span>
          </div>
          <div className="text-[10px] text-slate-600 font-mono">Avatar Console v0.2.0</div>
        </div>

        {/* Avatar Scene */}
        <div className="relative flex-1 min-h-0">
          <AvatarScene expression={expression} isSpeaking={isSpeaking} isThinking={isThinking} />

          {/* Overlay: Disclosure Banner */}
          <div className="pointer-events-none absolute top-4 left-4 right-4 z-10">
            <div className="rounded-md border border-amber-800/30 bg-amber-950/80 px-3 py-2 text-[10px] text-amber-200/90 backdrop-blur leading-relaxed">
              I'm Rob's Layer8 avatar—an AI representative trained on the platform
              architecture, product documentation, and Rob's approved operating
              principles. I can explain the system, explore use cases, and prepare
              next steps. Important commitments are reviewed by Rob.
            </div>
          </div>

          {/* Overlay: Operational Console */}
          <div className="absolute bottom-4 left-4 z-10 w-64">
            <OperationalConsole />
          </div>

          {/* Overlay: Mode Selector */}
          <div className="absolute bottom-4 right-4 z-10 w-56">
            <ModeSelector onModeChange={(mode) => console.log("Mode:", mode)} />
          </div>
        </div>
      </div>

      {/* Right: Chat + Actions */}
      <div className="flex w-full lg:w-[420px] flex-col border-t lg:border-t-0 lg:border-l border-slate-800">
        <ChatPanel />
        <div className="border-t border-slate-800 p-3">
          <ActionBar />
        </div>
      </div>
    </div>
  );
}
