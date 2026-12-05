import { create } from "zustand";

interface SettingsState {
  defaultExchange: "NSE" | "BSE" | "MCX";
  defaultTimeframe: string;
  setDefaultExchange: (ex: "NSE" | "BSE" | "MCX") => void;
  setDefaultTimeframe: (tf: string) => void;
}

export const useSettingsStore = create<SettingsState>((set) => ({
  defaultExchange: "NSE",
  defaultTimeframe: "1D",
  setDefaultExchange: (defaultExchange) => set({ defaultExchange }),
  setDefaultTimeframe: (defaultTimeframe) => set({ defaultTimeframe }),
}));
