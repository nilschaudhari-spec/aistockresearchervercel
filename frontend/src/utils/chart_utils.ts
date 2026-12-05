import { CandleBar } from "@/types/market";

export function minMaxPrices(candles: CandleBar[]): { min: number; max: number } {
  if (!candles.length) return { min: 0, max: 100 };
  let min = candles[0].low;
  let max = candles[0].high;
  for (const c of candles) {
    if (c.low < min) min = c.low;
    if (c.high > max) max = c.high;
  }
  return { min, max: max === min ? min + 1 : max };
}
