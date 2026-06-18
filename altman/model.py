"""Altman Z-Score models.

Edward Altman's Z-Score (1968) weights five financial ratios into a single
distress score. Three published variants are supported:

* ``original``  -- public manufacturers, uses **market** value of equity.
* ``private``   -- the Z' model for private firms, uses **book** value of equity.
* ``emerging``  -- the Z'' model for non-manufacturers / emerging markets,
                   drops the asset-turnover ratio (X5).

Each model maps the score to a zone: **safe**, **grey**, or **distress**.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Financials:
    """Inputs for the Z-Score. Provide market value for the original model and
    book value for the private / emerging models (or both)."""

    working_capital: float
    retained_earnings: float
    ebit: float
    total_assets: float
    total_liabilities: float
    sales: float = 0.0
    market_value_equity: float = 0.0
    book_value_equity: float = 0.0

    def ratios(self) -> dict[str, float]:
        if self.total_assets == 0:
            raise ValueError("total_assets must be non-zero")
        if self.total_liabilities == 0:
            raise ValueError("total_liabilities must be non-zero")
        return {
            "X1": self.working_capital / self.total_assets,
            "X2": self.retained_earnings / self.total_assets,
            "X3": self.ebit / self.total_assets,
            "X4_market": self.market_value_equity / self.total_liabilities,
            "X4_book": self.book_value_equity / self.total_liabilities,
            "X5": self.sales / self.total_assets,
        }


@dataclass
class _Model:
    name: str
    weights: dict[str, float]      # ratio key -> coefficient
    safe: float                    # >= safe  -> "safe"
    distress: float                # <  distress -> "distress"; between -> "grey"
    description: str


MODELS: dict[str, _Model] = {
    "original": _Model(
        name="original",
        weights={"X1": 1.2, "X2": 1.4, "X3": 3.3, "X4_market": 0.6, "X5": 1.0},
        safe=2.99, distress=1.81,
        description="Public manufacturers; uses market value of equity.",
    ),
    "private": _Model(
        name="private",
        weights={"X1": 0.717, "X2": 0.847, "X3": 3.107, "X4_book": 0.420, "X5": 0.998},
        safe=2.90, distress=1.23,
        description="Private firms (Z'); uses book value of equity.",
    ),
    "emerging": _Model(
        name="emerging",
        weights={"X1": 6.56, "X2": 3.26, "X3": 6.72, "X4_book": 1.05},
        safe=2.60, distress=1.10,
        description="Non-manufacturers / emerging markets (Z''); drops asset turnover.",
    ),
}


@dataclass
class ZScoreResult:
    model: str
    z_score: float
    zone: str                      # 'safe' | 'grey' | 'distress'
    components: dict[str, float]   # weighted contribution per ratio
    ratios: dict[str, float]
    safe_threshold: float
    distress_threshold: float

    @property
    def is_distressed(self) -> bool:
        return self.zone == "distress"


def _zone(model: _Model, z: float) -> str:
    if z >= model.safe:
        return "safe"
    if z < model.distress:
        return "distress"
    return "grey"


def compute_z(financials: Financials, model: str = "original") -> ZScoreResult:
    """Compute the Z-Score for the chosen model variant."""
    if model not in MODELS:
        raise KeyError(f"Unknown model {model!r}; choose from {list(MODELS)}")
    spec = MODELS[model]
    r = financials.ratios()

    components = {key: coef * r[key] for key, coef in spec.weights.items()}
    z = sum(components.values())
    return ZScoreResult(
        model=model,
        z_score=z,
        zone=_zone(spec, z),
        components=components,
        ratios={k: r[k] for k in spec.weights},
        safe_threshold=spec.safe,
        distress_threshold=spec.distress,
    )
