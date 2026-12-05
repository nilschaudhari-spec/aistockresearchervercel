"""Tests for AI Agent tool boundaries, LLM provider honesty, and 34-section multi-agent research."""

import pytest
from httpx import AsyncClient

from app.ai.providers.registry import get_llm_registry
from app.core.exceptions import AuthorizationError, ProviderNotConfiguredError
from app.core.permissions import is_agent_tool_allowed
from app.ai.tools.risk_tools import tool_evaluate_risk
from app.services.market_data_service import generate_sample_ohlcv


@pytest.mark.asyncio
async def test_agent_permissions_and_llm_unconfigured() -> None:
    assert is_agent_tool_allowed("technical_agent", "technical:analyze") is True
    assert is_agent_tool_allowed("technical_agent", "live_broker:place_order") is False
    assert is_agent_tool_allowed("supervisor_agent", "db:raw_sql") is False
    assert is_agent_tool_allowed("news_agent", "risk:calculate") is False

    with pytest.raises(AuthorizationError):
        tool_evaluate_risk("news_agent", "NSE:TCS", 100.0, 95.0, 110.0)

    llm = get_llm_registry().get("openai")
    assert llm.is_configured() is False
    with pytest.raises(ProviderNotConfiguredError):
        await llm.generate_structured("sys", "usr", {})


@pytest.mark.asyncio
async def test_full_multi_agent_research_workflow_34_sections(app_client: AsyncClient) -> None:
    await app_client.post(
        "/api/v1/auth/register",
        json={"email": "lead@example.com", "full_name": "Lead Researcher", "password": "Password123!"},
    )
    login = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "lead@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Ingest 60 days of candles + news + fundamentals
    bars = [b.model_dump(mode="json") for b in generate_sample_ohlcv("NSE:RELIANCE", days=60, start_price=2500.0)]
    await app_client.post(
        "/api/v1/market-data/candles/ingest",
        json={"canonical_symbol": "NSE:RELIANCE", "timeframe": "1D", "bars": bars},
        headers=headers,
    )
    await app_client.post(
        "/api/v1/news/ingest",
        json={"items": [{"title": "Reliance posts record EBITDA growth", "summary": "Strong retail and telecom margin", "source": "Reuters"}]},
        headers=headers,
    )
    await app_client.post(
        "/api/v1/fundamentals/analyze",
        json={
            "canonical_symbol": "NSE:RELIANCE",
            "metrics": {
                "revenue": 900000,
                "prev_revenue": 800000,
                "ebitda": 160000,
                "net_profit": 75000,
                "eps": 110,
                "prev_eps": 95,
                "equity": 750000,
                "total_debt": 220000,
                "operating_cash_flow": 120000,
                "capex": 40000,
                "price": 2600,
                "shares": 6760,
            },
        },
        headers=headers,
    )

    # Check agents registry endpoint
    agents_res = await app_client.get("/api/v1/agents", headers=headers)
    assert agents_res.status_code == 200
    assert len(agents_res.json()["agents"]) == 12

    # Run multi-agent research workflow
    res = await app_client.post(
        "/api/v1/research/run",
        json={"canonical_symbol": "NSE:RELIANCE", "request_text": "Full multi-agent research with backtest"},
        headers=headers,
    )
    assert res.status_code == 200
    body = res.json()
    report = body["report"]

    # Verify all 34 numbered sections exist
    expected_prefixes = [f"{i}_" for i in range(1, 35)]
    for prefix in expected_prefixes:
        assert any(k.startswith(prefix) for k in report.keys()), f"Missing section {prefix}"

    assert report["1_instrument"] == "NSE:RELIANCE"
    assert report["2_exchange"] == "NSE"
    assert 0.0 <= report["31_research_score"] <= 100.0
    assert 0.0 <= report["32_risk_score"] <= 100.0
    assert len(report["29_supporting_evidence"]) >= 1

    # Verify persisted report & workflow logs retrieval
    rep_list = await app_client.get("/api/v1/research/reports", headers=headers)
    assert rep_list.status_code == 200
    assert len(rep_list.json()) == 1

    rep_detail = await app_client.get(f"/api/v1/research/reports/{body['report_id']}", headers=headers)
    assert rep_detail.status_code == 200

    wf_logs = await app_client.get(f"/api/v1/agents/workflows/{body['workflow_id']}/logs", headers=headers)
    assert wf_logs.status_code == 200
    assert len(wf_logs.json()) >= 8
