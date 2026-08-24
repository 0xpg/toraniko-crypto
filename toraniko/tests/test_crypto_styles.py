import numpy as np
import polars as pl

from toraniko.styles import factor_carry, factor_liq, factor_vol


def panel(column, values):
    return pl.DataFrame(
        {"date": [1, 1, 2, 2, 3, 3], "symbol": ["BTC", "ETH"] * 3, column: values}
    )


def test_liquidity_scores_are_cross_sectional():
    result = factor_liq(panel("dollar_volume", [10, 20, 20, 80, 40, 320]), 2).collect()
    scores = result.filter(pl.col("date") == 3)["liq_score"].to_numpy()
    assert np.isclose(scores.mean(), 0)
    assert scores[1] > scores[0]


def test_volatility_scores_are_cross_sectional():
    result = factor_vol(panel("asset_returns", [0.01, 0.02, -0.01, -0.04, 0.01, 0.06]), 2).collect()
    scores = result.filter(pl.col("date") == 3)["vol_score"].to_numpy()
    assert np.isclose(scores.mean(), 0)
    assert scores[1] > scores[0]


def test_carry_scores_are_cross_sectional():
    result = factor_carry(panel("funding_rate", [0.001, -0.001, 0.002, 0.0, 0.003, 0.001]), 2).collect()
    scores = result.filter(pl.col("date") == 3)["carry_score"].to_numpy()
    assert np.isclose(scores.mean(), 0)
    assert scores[0] > scores[1]
