export interface PortfolioSummary {
  id: string;
  name: string;
  cash_balance: number;
  currency: string;
}

export interface PortfolioAnalysis {
  id: string;
  name: string;
  holdings: Array<{
    canonical_symbol: string;
    quantity: number;
    average_price: number;
    current_price: number;
    market_value: number;
    unrealized_pnl: number;
    unrealized_pnl_pct: number;
    sector: string;
  }>;
  performance: {
    total_invested: number;
    holdings_market_value: number;
    cash_balance: number;
    total_equity: number;
    unrealized_pnl: number;
    unrealized_pnl_pct: number;
  };
  allocation: {
    cash_pct: number;
    invested_pct: number;
    sector_allocation_pct: Record<string, number>;
    diversification_score: number;
  };
  risk: {
    within_limits: boolean;
    breaches: string[];
  };
}
