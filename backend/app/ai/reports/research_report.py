"""34-section reproducible, evidence-backed Research Report generator."""

from datetime import datetime, timezone
from typing import Any

from app.ai.scoring.composite_score import compute_composite_research_score


def build_34_section_research_report(state: dict[str, Any]) -> dict[str, Any]:
    """Assemble all 34 required research report sections from verified workflow state."""
    inst = state.get("instrument", {})
    freshness = state.get("freshness", {})
    tech = state.get("technical_analysis", {})
    patterns = state.get("pattern_analysis", {})
    news = state.get("news_analysis", {})
    fundamentals = state.get("fundamental_analysis") or {}
    regime = state.get("market_regime", {})
    derivatives = state.get("derivatives_analysis", {})
    backtest = state.get("backtest_analysis") or {}
    risk = state.get("risk_analysis", {})
    supervisor = state.get("agent_outputs", {}).get("supervisor_agent", {})

    entry = risk.get("entry_price", tech.get("last_close", 0.0))
    sl = risk.get("stop_loss", round(entry * 0.96, 2) if entry else 0.0)
    target = risk.get("target_price", round(entry * 1.08, 2) if entry else 0.0)
    rr = risk.get("risk_to_reward", 2.0)

    comp = compute_composite_research_score(
        technical_score=float(tech.get("technical_score", 50.0)),
        fundamental_data=fundamentals or None,
        news_summary=news or None,
        risk_summary=risk or None,
    )

    contradictions = state.get("contradictions", [])
    supporting = list(state.get("evidence", []))
    limitations = list(state.get("missing_data", []))
    limitations.append(
        "Research Disclaimer: Analytical output for educational/research purposes only; not SEBI-registered investment advice."
    )

    sources = [
        {"type": "market_data", "provider": freshness.get("provider", "local_historical_store"), "timestamp": freshness.get("timestamp")},
    ]
    for art in news.get("articles", [])[:5]:
        sources.append({"type": "news", "source": art.get("source"), "title": art.get("title"), "url": art.get("url")})

    ind = tech.get("indicators", {})
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workflow_id": state.get("workflow_id"),
        "1_instrument": inst.get("canonical_symbol", state.get("instrument_symbol")),
        "2_exchange": inst.get("exchange", "NSE"),
        "3_data_timestamp": freshness.get("timestamp"),
        "4_data_freshness": freshness,
        "5_market_regime": regime,
        "6_technical_analysis": {
            "trend": tech.get("trend", "neutral"),
            "momentum": tech.get("momentum", "moderate"),
            "technical_score": tech.get("technical_score", 50.0),
            "summary": supervisor.get("summary", ""),
        },
        "7_indicator_analysis": ind,
        "8_candlestick_patterns": patterns.get("candlestick_patterns", []),
        "9_chart_patterns": patterns.get("chart_patterns", []),
        "10_support": tech.get("support_levels", []),
        "11_resistance": tech.get("resistance_levels", []),
        "12_volume": patterns.get("volume_confirmation", {}),
        "13_relative_strength": {"rsi_14": ind.get("rsi_14"), "roc_12": ind.get("roc_12")},
        "14_fundamentals": fundamentals or {"status": "unavailable"},
        "15_news": news or {"count": 0, "articles": []},
        "16_sector": inst.get("sector", "Diversified"),
        "17_derivatives": derivatives or {"status": "unavailable"},
        "18_historical_analysis": backtest.get("metrics", {"status": "not_requested_or_short_history"}),
        "19_risk": risk,
        "20_scenario_analysis": {
            "bullish_probability_note": "Conditional on trend/volume follow-through",
            "base_entry": entry,
            "invalidation_stop": sl,
            "target": target,
        },
        "21_bullish_case": f"Sustained hold above support {tech.get('support_levels', [sl])[0] if tech.get('support_levels') else sl} targeting {target}.",
        "22_bearish_case": f"Breakdown below {sl} invalidates setup and signals downside momentum.",
        "23_neutral_case": f"Range-bound consolidation between {sl} and {target} while awaiting catalyst.",
        "24_potential_entry_scenarios": [{"type": "reference_zone", "price": entry}],
        "25_stop_loss_scenarios": [{"type": "atr_or_support_stop", "price": sl}],
        "26_target_scenarios": [{"type": "primary_target", "price": target}],
        "27_risk_to_reward": rr,
        "28_position_sizing_example": risk.get("position_sizing", {}),
        "29_supporting_evidence": supporting,
        "30_contradictory_evidence": contradictions,
        "31_research_score": comp["composite_research_score"],
        "32_risk_score": comp["risk_score"],
        "33_limitations": limitations,
        "34_sources": sources,
        "scoring_breakdown": comp,
    }
