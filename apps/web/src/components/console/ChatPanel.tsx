"use client";

import { useRef, useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

interface ChatMessage {
  role: "user" | "assistant" | "system";
  content: string;
  metadata?: {
    intent?: string;
    risk?: number;
    sources?: string[];
  };
}

export function ChatPanel() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "system",
      content:
        "I'm Rob's Layer8 avatar—an AI representative trained on the platform architecture, product documentation, and Rob's approved operating principles. I can explain the system, explore use cases, and prepare next steps. Important commitments are reviewed by Rob.",
    },
  ]);
  const [isTyping, setIsTyping] = useState(false);
  const [avatarExpression, setAvatarExpression] = useState("neutral");
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectRef = useRef<ReturnType<typeof setTimeout>>();

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const connect = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(
      `${process.env.NEXT_PUBLIC_API_WS_URL || "ws://localhost:8000"}/ws/chat?user_id=demo&session_id=demo-session&authority=1&mode=concierge`
    );
    wsRef.current = ws;

    ws.onopen = () => {
      console.log("[L8] WebSocket connected");
    };

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);

      if (msg.type === "chunk") {
        setIsSpeaking(true);
        setAvatarExpression("focused");
        setMessages((prev) => {
          const last = prev[prev.length - 1];
          if (last && last.role === "assistant") {
            return [...prev.slice(0, -1), { ...last, content: last.content + msg.content }];
          }
          return [...prev, { role: "assistant", content: msg.content }];
        });
      } else if (msg.type === "done") {
        setIsTyping(false);
        setIsSpeaking(false);
        setIsThinking(false);
        setAvatarExpression("neutral");
      } else if (msg.type === "status") {
        setIsThinking(true);
        if (msg.stage === "reviewing") setAvatarExpression("alert");
      } else if (msg.type === "risk") {
        if (msg.data?.requires_human_review) {
          setAvatarExpression("alert");
        }
      } else if (msg.type === "intent") {
        // Could trigger mode UI change here
      }
    };

    ws.onclose = () => {
      console.log("[L8] WebSocket disconnected, reconnecting...");
      reconnectRef.current = setTimeout(connect, 3000);
    };

    ws.onerror = () => {
      console.error("[L8] WebSocket error");
    };
  };

  useEffect(() => {
    connect();
    return () => {
      clearTimeout(reconnectRef.current);
      wsRef.current?.close();
    };
  }, []);

  const sendMessage = () => {
    if (!input.trim() || !wsRef.current) return;
    const text = input.trim();
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setInput("");
    setIsTyping(true);
    setIsThinking(true);
    setAvatarExpression("focused");
    wsRef.current.send(
      JSON.stringify({
        messages: [{ role: "user", content: text }],
        session_id: "demo-session",
        context: {},
      })
    );
  };

  return (
    <div className="flex h-full flex-col border-l border-slate-800 bg-slate-950">
      {/* Messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-4 space-y-3">
        <AnimatePresence initial={false}>
          {messages.map((m, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={`max-w-[92%] rounded-lg px-3 py-2.5 text-sm leading-relaxed ${
                m.role === "user"
                  ? "ml-auto bg-blue-600/15 text-blue-100 border border-blue-800/40"
                  : m.role === "system"
                  ? "bg-amber-900/15 text-amber-200/90 border border-amber-800/25 text-[11px]"
                  : "bg-slate-800/50 text-slate-200 border border-slate-700/40"
              }`}
            >
              {m.content}
            </motion.div>
          ))}
        </AnimatePresence>

        {isTyping && (
          <div className="flex gap-1 text-slate-500 text-xs pl-2">
            <motion.span animate={{ opacity: [0.3, 1, 0.3] }} transition={{ repeat: Infinity, duration: 1 }}>●</motion.span>
            <motion.span animate={{ opacity: [0.3, 1, 0.3] }} transition={{ repeat: Infinity, duration: 1, delay: 0.2 }}>●</motion.span>
            <motion.span animate={{ opacity: [0.3, 1, 0.3] }} transition={{ repeat: Infinity, duration: 1, delay: 0.4 }}>●</motion.span>
          </div>
        )}
      </div>

      {/* Input */}
      <div className="border-t border-slate-800 p-3">
        <div className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            placeholder="Ask the Layer8 Operator..."
            className="flex-1 rounded-md border border-slate-700 bg-slate-900/80 px-3 py-2 text-sm text-slate-200 placeholder:text-slate-500 focus:border-blue-600 focus:outline-none focus:ring-1 focus:ring-blue-600/30 transition-all"
          />
          <button
            onClick={sendMessage}
            disabled={!input.trim()}
            className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-500 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
