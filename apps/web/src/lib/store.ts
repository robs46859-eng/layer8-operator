import { create } from "zustand";
import { devtools } from "zustand/middleware";

interface ConsoleState {
  connected: boolean;
  logs: string[];
  activeTab: string;
  setConnected: (value: boolean) => void;
  addLog: (message: string) => void;
  setActiveTab: (tab: string) => void;
}

export const useConsoleStore = create<ConsoleState>()(
  devtools(
    (set) => ({
      connected: false,
      logs: [],
      activeTab: "avatar",
      setConnected: (value) => set({ connected: value }),
      addLog: (message) =>
        set((state) => ({
          logs: [...state.logs.slice(-499), `[${new Date().toISOString()}] ${message}`],
        })),
      setActiveTab: (tab) => set({ activeTab: tab }),
    }),
    { name: "layer8-console-store" }
  )
);

interface AvatarState {
  expression: "neutral" | "happy" | "focused" | "alert";
  gesture: "idle" | "wave" | "point" | "fold";
  setExpression: (e: AvatarState["expression"]) => void;
  setGesture: (g: AvatarState["gesture"]) => void;
}

export const useAvatarStore = create<AvatarState>()(
  devtools(
    (set) => ({
      expression: "neutral",
      gesture: "idle",
      setExpression: (e) => set({ expression: e }),
      setGesture: (g) => set({ gesture: g }),
    }),
    { name: "layer8-avatar-store" }
  )
);
