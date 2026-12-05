export interface ScannerResultItem {
  instrument_id: string;
  canonical_symbol: string;
  symbol: string;
  name: string;
  exchange: string;
  instrument_type: string;
  sector: string;
  price: number;
  change_pct: number;
  volume: number;
  relative_volume: number;
  trend: string;
  technical_score: number;
  pattern: string;
  market_regime: string;
  research_score: number;
  risk_score: number;
  trigger: string;
  evidence: string[];
  timestamp: string;
}

export interface ScanProfile {
  id: string;
  name: string;
  category: string;
  description: string;
  filters: Record<string, unknown>;
}
