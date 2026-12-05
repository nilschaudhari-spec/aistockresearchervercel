"""Fundamental component scoring."""


def compute_fundamental_component_score(fundamental_data: dict | None) -> float:
    if not fundamental_data:
        return 50.0
    return round(float(fundamental_data.get("fundamental_score", 50.0)), 2)
