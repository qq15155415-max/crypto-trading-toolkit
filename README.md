# Crypto Trading Toolkit (Lite) - Free Pine Script Indicators, Futures Position Size Calculator & Risk Checklist

Free, open-source tools for **crypto futures, SMC (Smart Money Concepts) and price-action traders**:
TradingView **Pine Script v5** indicators for session liquidity and ATR-based risk sizing, a standalone
**Python position size calculator** for perpetual futures, and a practical **pre-trade risk checklist**.

Everything here runs locally or on TradingView. No API keys, no sign-ups, no dependencies.

> **Not financial advice.** These are educational tools. Crypto futures and leverage trading involve a substantial risk of loss.

---

## What's inside (free)

| File | What it does |
|---|---|
| [`indicators/session_liquidity_lite.pine`](indicators/session_liquidity_lite.pine) | Marks the **Asian, London and New York sessions**, draws each session's high/low and extends them as **liquidity levels** until swept, plots **Previous Day High / Low (PDH/PDL)**, marks sweeps and provides alerts. |
| [`indicators/atr_risk_position_sizer_lite.pine`](indicators/atr_risk_position_sizer_lite.pine) | **ATR-based dynamic stop-loss** distance plus an on-chart table: risk amount, position size (units & notional), margin at your leverage, estimated liquidation distance and a leverage warning. |
| [`indicators/MTF_EMA_VWAP_Trend_ATR_Lite.pine`](indicators/MTF_EMA_VWAP_Trend_ATR_Lite.pine) | Non-repainting **MTF EMA & session VWAP trend filter** with **1x StdDev bands**, an **ATR stop-loss / TP1 / TP2** overlay, a live trend dashboard and alerts. Works on the **TradingView Free** plan. |
| [`tools/futures_position_calculator.py`](tools/futures_position_calculator.py) | Python 3 CLI for **USDT perpetual futures**: position size from risk %, margin, liquidation check, gross & **fee-adjusted R:R**, break-even win rate and **fee-adjusted net PnL** at TP and SL. |
| [`checklists/pre_trade_risk_checklist.md`](checklists/pre_trade_risk_checklist.md) | Actionable **pre-trade risk management checklist**: risk, setup, costs & conditions, and trade plan. |

### FREE indicator: MTF EMA & VWAP Trend + ATR Risk Levels (Lite)

[`indicators/MTF_EMA_VWAP_Trend_ATR_Lite.pine`](indicators/MTF_EMA_VWAP_Trend_ATR_Lite.pine) is a free, open-source **TradingView Pine Script v5** overlay for structured pre-trade planning. It runs on the **TradingView Free** plan.

**Features**

- Non-repainting multi-timeframe trend filter: fast/slow EMA alignment plus a higher-timeframe EMA taken from the prior confirmed HTF bar (`lookahead` off).
- Session VWAP with optional 1x volume-weighted standard-deviation bands.
- ATR-based risk levels drawn on a fresh bullish or bearish alignment: stop-loss, TP1 and TP2, with an entry label.
- Live trend dashboard (trend state, EMA stack, HTF EMA, VWAP side, ATR and stop distance).
- Alerts for a new bullish alignment, a new bearish alignment, and a session VWAP cross.

**繁中說明：** 這是免費、不重繪的多時間框架趨勢濾網。它結合快慢 EMA、較高時間框架 EMA（只用已確認的前一根 K 線）與當日 VWAP（含 1 倍標準差通道），並在新的多空對齊時用 ATR 畫出止損、TP1 與 TP2。圖表上有即時儀表板，並可設定多頭、空頭與 VWAP 穿越警報。僅供教育用途，並非投資建議。

**Install in the Pine Editor (3 steps)**

1. On [TradingView](https://www.tradingview.com/) (the Free plan is enough), open a chart and the **Pine Editor**.
2. Copy all of [`indicators/MTF_EMA_VWAP_Trend_ATR_Lite.pine`](indicators/MTF_EMA_VWAP_Trend_ATR_Lite.pine), replace the editor template, then click **Save**.
3. Click **Add to chart**. Turn the higher-timeframe filter, VWAP bands, ATR levels and dashboard on or off from the indicator settings.

More free tools live on the [Crypto Hub](https://qq15155415-max.github.io/crypto-hub/). The full **$15 3-Indicator TradingView Pine v5 Pack** (Session Liquidity & Killzones, MTF EMA/VWAP Trend + ATR Stops, Volume Spike & FVG / Structure Scanner) is at [nebularis480.gumroad.com/l/xyjoq](https://nebularis480.gumroad.com/l/xyjoq).

**Educational use only.** This indicator does not place orders and is **not financial advice (NFA)**. Crypto and leveraged trading can lose more than your margin. Do your own research.

## Quick start

### TradingView indicators (Pine Script v5)

1. Open a chart on [TradingView](https://www.tradingview.com/) and open the **Pine Editor** (bottom panel).
2. Open one of the `.pine` files above, copy all of its code.
3. Delete the default template in the Pine Editor, paste the code, click **Save**, then **Add to chart**.
4. Adjust inputs (session times, timezone, account equity, risk %) from the indicator's settings (gear icon).

Tips:
- `session_liquidity_lite.pine` works best on intraday timeframes (1m-1h). Session times are read in the selected timezone (default New York time).
- `atr_risk_position_sizer_lite.pine` sizes the position so that the loss at the ATR stop, **including round-trip fees**, stays within your risk %.

### Python futures position calculator

Requires Python 3.8+ (standard library only).

```bash
# Command-line mode (long is detected automatically because the stop is below entry)
python3 tools/futures_position_calculator.py --equity 1000 --risk 1 --entry 65000 --stop 64350 --tp 66950 --leverage 10

# Short example with high leverage (shows the liquidation-before-stop warning)
python3 tools/futures_position_calculator.py --equity 500 --risk 1.5 --entry 3200 --stop 3260 --tp 3050 --leverage 75

# Interactive mode
python3 tools/futures_position_calculator.py
```

Example output:

```text
==============================================================
 Crypto Futures Position Calculator (Lite)  -  LONG
==============================================================
 Account equity          : 1,000.00
 Risk per trade          : 1%  = 10.00
 Entry / Stop / Target   : 65000 / 64350 / 66950
--------------------------------------------------------------
 Stop distance           : 650  (1.00%)
 Target distance         : 3.00%
 Position size (units)   : 0.013992
 Position notional       : 909.50
 Leverage / margin       : 10x  ->  margin 90.95
--------------------------------------------------------------
 Reward : Risk (gross)   : 3.00 R
 Reward : Risk (net fees): 2.64 R
 Break-even win rate     : 27.5%
 Net PnL at take-profit  : +26.36  (+2.64% of equity)
 Net PnL at stop-loss    : -10.00  (-1.00% of equity)
 Fees (entry + TP exit)  : 0.92
--------------------------------------------------------------
 Est. liquidation price  : 58,825.00  (9.50% from entry)
 Liquidation check       : OK - liquidation is beyond the stop-loss
==============================================================
```

Optional flags: `--fee` (taker fee per side, default 0.05%), `--mmr` (maintenance margin rate, default 0.5%),
`--funding` (expected funding cost as % of notional). Run `--help` for details.

**Liquidation estimate:** isolated margin, `long ≈ entry × (1 − 1/leverage + MMR)`, `short ≈ entry × (1 + 1/leverage − MMR)`.
Exchanges differ slightly (fees, margin tiers, cross margin), so always confirm the liquidation price shown by your exchange.

## Free Open-Source Lite vs. Complete Pro Toolkits

This repository is the **free Lite edition**. The Pro toolkits add more indicators, bilingual (English / 繁體中文)
spreadsheets, PDF guides and ready-made templates.

| | Free Open-Source Lite (this repo) | Complete Pro Toolkits on Gumroad |
|---|---|---|
| Session liquidity | Asian / London / NY session highs & lows, PDH/PDL, sweep marks & alerts | **TradingView Indicator Pack ($15):** Session Liquidity **& Killzones**, MTF EMA/VWAP Trend + ATR Stops, Volume Spike & FVG / Structure Scanner, setup guide - [get the pack](https://nebularis480.gumroad.com/l/xyjoq) |
| Risk & position sizing | ATR risk sizer table + Python futures calculator | **Trading Journal & Risk Calculator Toolkit ($9):** Excel/Google Sheets journal with dashboard, equity curve, position & risk calculator, liquidation distance and fee-rebate savings - [get the toolkit](https://nebularis480.gumroad.com/l/pnuer) |
| Pre-trade checklist | Markdown checklist | **Free ($0+) Pre-Trade Risk Checklist** printable PDF (EN / 繁中) - [download free](https://nebularis480.gumroad.com/l/wppqd) |
| Strategy | - | **Crypto & Futures Strategy Playbook ($7):** 25 setups with charts - [get the playbook](https://nebularis480.gumroad.com/l/kqoya) |
| Airdrops & yield | - | **Crypto Airdrop, Campaign & Yield Tracker ($9)** spreadsheet - [get the tracker](https://nebularis480.gumroad.com/l/arufsnp) |
| All products | - | **Storefront:** [nebularis480.gumroad.com](https://nebularis480.gumroad.com/) |
| Free exchange tools | - | **Live Crypto Alpha Hub:** fee rebates, campaigns and free tools - [crypto-hub](https://qq15155415-max.github.io/crypto-hub/) |

*Some Pro products are affiliate-linked from our own store. Educational content only.*

## Formulas used

```text
Risk amount        = Account equity × Risk %
Position size      = Risk amount / (Stop distance per unit + round-trip fees per unit)
Notional           = Position size × Entry
Margin             = Notional / Leverage
Reward : Risk      = Target distance / Stop distance        (net version uses fee-adjusted PnL)
Break-even winrate = 1 / (1 + net R:R)
```

## Contributing

Issues and pull requests that fix bugs or improve clarity are welcome. Please keep changes focused and tested.

## License

[MIT](LICENSE) - free to use, modify and share.

## Disclaimer

This repository is provided for **educational and informational purposes only** and does **not** constitute financial,
investment or trading advice (**NFA**). Trading cryptocurrencies, futures and other leveraged products carries a high
level of risk and may not be suitable for everyone; you can lose more than your initial margin. Past performance or
example calculations do not guarantee future results. Always do your own research and never trade money you cannot afford to lose.
