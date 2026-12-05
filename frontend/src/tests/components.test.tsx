import "@testing-library/jest-dom";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AgentStatusGrid } from "@/components/agents/agent_status";
import { BacktestResultsPanel } from "@/components/backtesting/backtest_results";
import { CandlestickChart } from "@/components/charts/candlestick_chart";
import { DataStatusBadge } from "@/components/common/data_status";
import { StructuredDataCard } from "@/components/common/structured_data_card";
import { ResearchReportView } from "@/components/research/research_report";
import { ResearchScoreCard } from "@/components/research/research_score";
import { ScannerTable } from "@/components/scanner/scanner_table";
import { formatINR, formatPct } from "@/utils/formatters";

describe("Frontend core components & formatters", () => {
  it("formats INR currency and percentage cleanly", () => {
    expect(formatINR(2500)).toContain("2,500");
    expect(formatPct(1.234)).toBe("+1.23%");
  });

  it("renders ResearchScoreCard and DataStatusBadge honestly", () => {
    render(
      <div>
        <ResearchScoreCard researchScore={74.5} riskScore={31.2} />
        <DataStatusBadge
          freshness={{
            provider: "local_historical_store",
            timestamp: "2026-11-28T09:15:00Z",
            is_delayed: true,
            delay_seconds: 900,
            quality_score: 100,
            status: "delayed",
            last_successful_update: "2026-11-28T09:15:00Z",
          }}
        />
      </div>
    );
    expect(screen.getByText("74.5 / 100")).toBeInTheDocument();
    expect(screen.getByText(/Delayed\/Historical/)).toBeInTheDocument();
  });

  it("renders CandlestickChart, ScannerTable, BacktestResultsPanel, and AgentStatusGrid", () => {
    render(
      <div>
        <CandlestickChart
          candles={[
            { timestamp: "2026-11-01T00:00:00Z", open: 100, high: 105, low: 98, close: 103, volume: 1000 },
            { timestamp: "2026-11-02T00:00:00Z", open: 103, high: 108, low: 101, close: 107, volume: 1200 },
          ]}
        />
        <ScannerTable
          results={[
            {
              instrument_id: "1",
              canonical_symbol: "NSE:RELIANCE",
              symbol: "RELIANCE",
              name: "Reliance",
              exchange: "NSE",
              instrument_type: "EQ",
              sector: "Energy",
              price: 2550,
              change_pct: 1.4,
              volume: 1000000,
              relative_volume: 1.6,
              trend: "bullish",
              technical_score: 76,
              pattern: "Resistance Breakout",
              market_regime: "trending",
              research_score: 79,
              risk_score: 28,
              trigger: "Resistance Breakout",
              evidence: ["Above EMA20"],
              timestamp: "2026-11-28T00:00:00Z",
            },
          ]}
        />
        <BacktestResultsPanel
          data={{
            id: "bt1",
            canonical_symbol: "NSE:RELIANCE",
            timeframe: "1D",
            initial_capital: 1000000,
            final_equity: 1120000,
            metrics: {
              total_return_pct: 12.0,
              cagr_pct: 24.0,
              win_rate_pct: 60.0,
              profit_factor: 2.1,
              expectancy: 1500,
              avg_win: 4000,
              avg_loss: -1800,
              max_drawdown_pct: 4.5,
              sharpe_ratio: 1.85,
              sortino_ratio: 2.3,
              exposure_pct: 45,
              total_trades: 10,
            },
            trades: [],
            equity_curve: [],
          }}
        />
        <AgentStatusGrid agents={[{ name: "supervisor_agent", class: "SupervisorAgent" }]} />
      </div>
    );
    expect(screen.getByText(/OHLC Candlestick Chart \(2 bars\)/)).toBeInTheDocument();
    expect(screen.getByText("NSE:RELIANCE")).toBeInTheDocument();
    expect(screen.getByText("1.85")).toBeInTheDocument();
    expect(screen.getByText("supervisor_agent")).toBeInTheDocument();
  });

  it("renders ResearchReportView cleanly without raw JSON <pre> blocks", () => {
    const { container } = render(
      <ResearchReportView
        report={{
          "1_instrument": "NSE:TCS",
          "2_exchange": "NSE",
          "3_data_timestamp": "2026-11-28T15:30:00Z",
          "4_data_freshness": { provider: "local_historical_store", is_delayed: true },
          "5_market_regime": { regime: "sideways_consolidation" },
          "6_technical_analysis": {
            trend: "bullish",
            momentum: "strong",
            technical_score: 68,
            summary: "Hold above support 3988.96 targeting 4198.63.",
          },
          "7_indicator_analysis": {
            rsi_14: 61.4,
            macd: 18.2,
            macd_signal: 14.5,
            adx_14: 22.8,
            supertrend: 4050.0,
            supertrend_direction: "bullish",
            sma_20: 4100.0,
            sma_50: 4020.0,
            sma_200: 3910.0,
            bb_lower: 3995.0,
            bb_upper: 4210.0,
            atr_14: 45.2,
            vwap: 4132.1,
          },
          "10_support": [3988.96, 3920.0],
          "11_resistance": [4198.63],
          "14_fundamentals": { status: "unavailable" },
          "15_news": {
            count: 0,
            avg_sentiment_score: 0,
            contradictory_news: false,
            provider_status: { provider: "configured_news_api", configured: false, status: "unconfigured" },
            articles: [],
          },
          "19_risk": {
            entry_price: 4125.0,
            stop_loss: 4055.0,
            target_price: 4265.0,
            risk_to_reward: 2.0,
            risk_score: 22.53,
            approved: true,
            event_risk: false,
            position_sizing: { quantity: 430, position_value: 1778749.83, risk_amount: 30000, per_unit_risk: 34.91 },
            atr_position_sizing: { atr_stop_loss: 4111.35 },
            liquidity: { avg_daily_turnover_inr: 7983346202.8, order_to_turnover_pct: 0.0297, liquidity_tier: "high", liquid_enough: true },
            violations: [],
          },
          "21_bullish_case": "Sustained hold above support 3988.96 targeting 4198.63.",
          "22_bearish_case": "Breakdown below 4120.09 invalidates setup.",
          "23_neutral_case": "Range-bound consolidation between 4120.09 and 4198.63.",
          "29_supporting_evidence": ["Trend bullish with strong momentum"],
          "31_research_score": 61.32,
          "32_risk_score": 22.53,
          "33_limitations": ["News feed unconfigured"],
          "34_sources": ["local_historical_store"],
        }}
      />
    );
    expect(container.querySelectorAll("pre").length).toBe(0);
    expect(screen.getByText("61.32 / 100")).toBeInTheDocument();
    expect(screen.getByText("Risk Approved")).toBeInTheDocument();
    expect(screen.getByText("Feed Unavailable")).toBeInTheDocument();
    expect(screen.getByText(/430 shares/)).toBeInTheDocument();
    expect(screen.getByText(/₹3,988.96/)).toBeInTheDocument();
  });

  it("renders StructuredDataCard recursively with nested panels and tables without <pre>", () => {
    const { container } = render(
      <StructuredDataCard
        title="Platform Summary"
        data={{
          virtual_cash: 1000000,
          live_trading_enabled: false,
          safety_locks: {
            paper_isolated: true,
            max_risk_pct: 1.5,
          },
          positions: [{ symbol: "NSE:RELIANCE", qty: 10, avg_price: 2500 }],
        }}
      />
    );
    expect(container.querySelectorAll("pre").length).toBe(0);
    expect(screen.getByText("Platform Summary")).toBeInTheDocument();
    expect(screen.getByText("₹10,00,000")).toBeInTheDocument();
    expect(screen.getByText("1.5%")).toBeInTheDocument();
    expect(screen.getByText("NSE:RELIANCE")).toBeInTheDocument();
  });
});
