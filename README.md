# toraniko crypto

₿ factor risk for crypto

a small characteristic factor model for systematic crypto portfolios. estimate market, category, and style returns from a cross-section of tokens, then use the residuals for risk and portfolio construction.

forked from [toraniko](https://github.com/0xfdf/toraniko).

## factors

- momentum from lagged returns
- size from circulating market cap
- liquidity from trailing dollar volume
- volatility from trailing realized returns
- carry from perpetual funding
- custom token or protocol factors

categories are one-hot exposures such as l1, l2, defi, exchange, gaming, infrastructure, and meme. use one stable classification per observation and avoid future information.

## install

```bash
pip install -e .
```

python 3.10+; numpy and polars are the only runtime dependencies.

## data

the model expects tidy polars frames:

```text
returns     date | symbol | asset_returns
weights     date | symbol | market_cap
categories  date | symbol | l1 | l2 | defi | exchange | ...
styles      date | symbol | mom_score | sze_score | liq_score | vol_score | carry_score
```

use circulating market cap, adjusted prices, point-in-time categories, and delisted tokens. for perpetuals, align funding to the return interval before computing carry.

## example

```python
from toraniko.model import estimate_factor_returns
from toraniko.styles import factor_carry, factor_liq, factor_mom, factor_sze, factor_vol

mom = factor_mom(returns, trailing_days=90, half_life=30, lag=1).collect()
size = factor_sze(market_caps).collect()
liquidity = factor_liq(volumes, trailing_periods=30).collect()
volatility = factor_vol(returns, trailing_periods=30).collect()
carry = factor_carry(funding, trailing_periods=21).collect()

styles = mom.join(size, on=["date", "symbol"])
styles = styles.join(liquidity, on=["date", "symbol"])
styles = styles.join(volatility, on=["date", "symbol"])
styles = styles.join(carry, on=["date", "symbol"])

factor_returns, residual_returns = estimate_factor_returns(
    returns,
    market_caps,
    categories,
    styles,
    winsor_factor=0.05,
)
```

the regression uses the square root of circulating market cap as its weight proxy. category returns are constrained to sum to zero around the crypto market factor.

## caveats

this is a research model, not an execution engine. token histories are short, categories drift, funding differs by venue, and market-cap data is easy to contaminate with stale supply. validate the inputs before trusting the outputs.

## license

mit licensed. see [LICENSE](LICENSE).
