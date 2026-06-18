"""Altman Z-Score: bankruptcy / financial-distress prediction from balance-sheet
and income-statement ratios. Supports the original (public manufacturer),
private-firm (Z'), and non-manufacturer / emerging-market (Z'') variants."""

from .model import Financials, ZScoreResult, MODELS, compute_z

__all__ = ["Financials", "ZScoreResult", "MODELS", "compute_z"]
