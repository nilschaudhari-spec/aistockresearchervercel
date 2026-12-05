export interface CandleBar {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  provider?: string;
}

export interface DataFreshness {
  provider: string;
  timestamp: string;
  is_delayed: boolean;
  delay_seconds: number;
  quality_score: number;
  status: string;
  last_successful_update: string;
}

export interface Instrument {
  id: string;
  canonical_symbol: string;
  exchange: "NSE" | "BSE" | "MCX";
  symbol: string;
  name: string;
  instrument_type: string;
  segment: string;
  sector: string;
  lot_size: number;
}
