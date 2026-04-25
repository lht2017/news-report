"use client";

import { createContext, useContext, ReactNode } from "react";
import { useSubscribe } from "@/hooks/useSubscribe";
import { useCollect } from "@/hooks/useCollect";
import { useLocalStorage } from "@/hooks/useLocalStorage";

interface PushSettings {
  enabled: boolean;
  timeStart: string;
  timeEnd: string;
  minLevel: number;
}

interface GlobalContextType {
  subscribe: ReturnType<typeof useSubscribe>;
  collect: ReturnType<typeof useCollect>;
  pushSettings: PushSettings;
  setPushSettings: (settings: PushSettings) => void;
}

const GlobalContext = createContext<GlobalContextType | null>(null);

const DEFAULT_PUSH_SETTINGS: PushSettings = {
  enabled: true,
  timeStart: "09:00",
  timeEnd: "21:00",
  minLevel: 4,
};

export function GlobalProvider({ children }: { children: ReactNode }) {
  const subscribe = useSubscribe();
  const collect = useCollect();
  const [pushSettings, setPushSettings] = useLocalStorage<PushSettings>(
    "push_settings",
    DEFAULT_PUSH_SETTINGS
  );

  return (
    <GlobalContext.Provider
      value={{
        subscribe,
        collect,
        pushSettings,
        setPushSettings,
      }}
    >
      {children}
    </GlobalContext.Provider>
  );
}

export function useGlobal() {
  const context = useContext(GlobalContext);
  if (!context) {
    throw new Error("useGlobal must be used within a GlobalProvider");
  }
  return context;
}
