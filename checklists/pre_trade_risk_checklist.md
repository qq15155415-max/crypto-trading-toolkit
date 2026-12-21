# Pre-Trade Risk Checklist (Lite)

A short checklist to run **before every crypto futures trade**. If any item in
section A fails, do not enter. Items in B and C are there to stop low-quality
trades and hidden costs.

> Educational only - not financial advice. Futures trading involves substantial risk of loss.

## A. Risk (must all be YES)

- [ ] **Risk per trade is fixed and small** - usually 0.5% to 1% of account equity, fees included.
- [ ] **Position size comes from the stop distance**, not from available margin.
      `Position size = (Equity x Risk %) / (Stop distance + round-trip fees per unit)`
- [ ] **Stop-loss is placed before entry** and will not be widened or removed.
- [ ] **Liquidation price is beyond the stop-loss** with a buffer. If not, lower the leverage.
      Rough isolated-margin estimate: `Liquidation distance ≈ 1 / Leverage − Maintenance margin rate`
- [ ] **Daily / weekly loss limit not reached** (a common rule: stop for the day at −3%).
- [ ] **Total open risk is acceptable** - correlated positions (e.g. BTC + ETH longs) count together.

## B. Setup

- [ ] Higher-timeframe trend or bias agrees with the trade direction (or you knowingly trade a counter-trend setup with smaller size).
- [ ] Entry is at a **planned level** (support/resistance, order block, fair value gap, previous session high/low) - not in the middle of a range.
- [ ] There is a clear **invalidation point** that defines the stop.
- [ ] **Reward-to-risk is at least 2:1 after fees.**
- [ ] You are not entering right after a big impulsive candle out of FOMO.

## C. Costs & conditions

- [ ] **Funding rate** and next funding time checked; funding will not quietly eat the target.
- [ ] **Fees** (maker/taker) checked - on tight scalps fees can be a large share of the risk.
- [ ] **Liquidity / spread** is fine for your size (especially on small-cap altcoins).
- [ ] **No major scheduled event** (CPI, FOMC, token unlocks, exchange maintenance) inside the holding window - or size is reduced.
- [ ] Leverage is a **result** of position size and margin, not a goal.

## D. Plan recorded

- [ ] Written down: pair, direction, setup, entry, stop, target, size, leverage, risk %.
- [ ] Exit plan defined (full target, partial take-profit, break-even rule).
- [ ] You accept the loss at the stop **before** clicking buy/sell.

## Quick example

| Input | Value |
|---|---|
| Account equity | 1,000 USDT |
| Risk per trade | 1% = 10 USDT |
| Entry | 65,000 |
| Stop-loss | 64,350 (1.00% away) |
| Take-profit | 66,950 (3.00% away) |
| Leverage | 10x |

Result (fees 0.05% per side): position ≈ 0.0140 BTC ≈ 910 USDT notional, margin ≈ 91 USDT,
net loss at stop ≈ 10 USDT, net profit at target ≈ 26 USDT, fee-adjusted R:R ≈ 2.6,
estimated liquidation ≈ 58,825 (9.5% away, safely beyond the stop).

Run the numbers yourself with [`tools/futures_position_calculator.py`](../tools/futures_position_calculator.py)
or on the chart with [`indicators/atr_risk_position_sizer_lite.pine`](../indicators/atr_risk_position_sizer_lite.pine).

---

Want a printable PDF version? The **free Pre-Trade Risk Checklist** is here:
<https://nebularis480.gumroad.com/l/wppqd>
