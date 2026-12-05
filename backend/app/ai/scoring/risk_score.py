"""Risk component scoring."""


def compute_risk_component_score(risk_summary: dict | None) -> float:
    if not risk_summary:
        return 50.0
    return round(float(risk_summary.get("risk_score", 50.0)), 2)
