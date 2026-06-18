import pytest

from altman import Financials, MODELS, compute_z


def _healthy(**ov):
    base = dict(
        working_capital=400, retained_earnings=600, ebit=300, total_assets=2000,
        total_liabilities=700, sales=2400, market_value_equity=1800,
        book_value_equity=1300,
    )
    base.update(ov)
    return Financials(**base)


def _weak(**ov):
    base = dict(
        working_capital=-150, retained_earnings=-200, ebit=20, total_assets=2000,
        total_liabilities=1750, sales=1100, market_value_equity=300,
        book_value_equity=250,
    )
    base.update(ov)
    return Financials(**base)


def test_original_formula_matches_manual():
    f = _healthy()
    r = f.ratios()
    expected = (1.2 * r["X1"] + 1.4 * r["X2"] + 3.3 * r["X3"]
                + 0.6 * r["X4_market"] + 1.0 * r["X5"])
    assert compute_z(f, "original").z_score == pytest.approx(expected)


def test_healthy_firm_is_safe():
    assert compute_z(_healthy(), "original").zone == "safe"


def test_distressed_firm_is_distress():
    res = compute_z(_weak(), "original")
    assert res.zone == "distress"
    assert res.is_distressed


def test_all_three_models_run():
    f = _healthy()
    for model in MODELS:
        res = compute_z(f, model)
        assert res.model == model
        assert res.zone in {"safe", "grey", "distress"}


def test_emerging_model_drops_x5():
    res = compute_z(_healthy(), "emerging")
    assert "X5" not in res.components
    assert "X4_book" in res.components


def test_private_model_uses_book_equity():
    res = compute_z(_healthy(), "private")
    assert "X4_book" in res.ratios
    assert "X4_market" not in res.ratios


def test_grey_zone_between_thresholds():
    # Tune a firm to land between distress and safe in the original model.
    f = _healthy(market_value_equity=600, retained_earnings=200, ebit=260, sales=2200,
                 working_capital=100)
    res = compute_z(f, "original")
    assert res.distress_threshold <= res.z_score < res.safe_threshold
    assert res.zone == "grey"


def test_components_sum_to_score():
    res = compute_z(_healthy(), "private")
    assert sum(res.components.values()) == pytest.approx(res.z_score)


def test_zero_assets_raises():
    with pytest.raises(ValueError):
        compute_z(_healthy(total_assets=0), "original")


def test_unknown_model_raises():
    with pytest.raises(KeyError):
        compute_z(_healthy(), "nope")


def test_higher_leverage_lowers_score():
    low_lev = compute_z(_healthy(total_liabilities=500), "original").z_score
    high_lev = compute_z(_healthy(total_liabilities=1500), "original").z_score
    assert high_lev < low_lev
