#!/usr/bin/env python3
"""Crypto perpetual futures position size & risk calculator (Lite).

Calculates, for a long or short USDT-margined perpetual trade:
  * risk amount and position size from account equity, risk % and stop distance
  * notional value and required margin at the chosen leverage
  * approximate liquidation price and whether liquidation sits beyond the stop
  * reward-to-risk ratio (gross and fee-adjusted)
  * fee-adjusted net PnL at the take-profit and at the stop-loss

Standard library only. Educational tool - not financial advice.

Examples:
  python3 futures_position_calculator.py --equity 1000 --risk 1 --entry 65000 \
      --stop 64350 --tp 66950 --leverage 10
  python3 futures_position_calculator.py            # interactive mode
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass


@dataclass
class TradePlan:
    equity: float
    risk_pct: float
    entry: float
    stop: float
    take_profit: float
    leverage: float = 10.0
    fee_pct: float = 0.05      # taker fee per side, in percent
    mmr_pct: float = 0.5       # maintenance margin rate, in percent
    funding_pct: float = 0.0   # expected funding cost over the holding period, in percent of notional

    @property
    def direction(self) -> str:
        return "long" if self.stop < self.entry else "short"


def validate(p: TradePlan) -> list[str]:
    errors = []
    if p.equity <= 0:
        errors.append("Account equity must be > 0.")
    if not 0 < p.risk_pct <= 100:
        errors.append("Risk % must be between 0 and 100.")
    if min(p.entry, p.stop, p.take_profit) <= 0:
        errors.append("Entry, stop-loss and take-profit must be > 0.")
    if p.leverage < 1:
        errors.append("Leverage must be >= 1.")
    if p.stop == p.entry:
        errors.append("Stop-loss cannot equal entry.")
    if p.take_profit == p.entry:
        errors.append("Take-profit cannot equal entry.")
    if p.stop != p.entry and p.take_profit != p.entry:
        if (p.stop < p.entry) != (p.take_profit > p.entry):
            errors.append("Take-profit must be on the opposite side of entry from the stop-loss.")
    if p.fee_pct < 0 or p.mmr_pct < 0:
        errors.append("Fees and maintenance margin rate cannot be negative.")
    return errors


def liquidation_price(entry: float, leverage: float, mmr_pct: float, direction: str) -> float:
    """Approximate isolated-margin liquidation price for USDT-margined perpetuals.

    long : entry * (1 - 1/leverage + mmr)
    short: entry * (1 + 1/leverage - mmr)
    Exchanges differ slightly (fees, tiered MMR); treat this as an estimate.
    """
    mmr = mmr_pct / 100.0
    if direction == "long":
        return max(0.0, entry * (1.0 - 1.0 / leverage + mmr))
    return entry * (1.0 + 1.0 / leverage - mmr)


def calculate(p: TradePlan) -> dict:
    d = p.direction
    sign = 1.0 if d == "long" else -1.0
    risk_amount = p.equity * p.risk_pct / 100.0
    stop_dist = abs(p.entry - p.stop)
    tp_dist = abs(p.take_profit - p.entry)
    fee = p.fee_pct / 100.0

    # Loss per unit if stopped = price distance + entry fee + exit fee at the stop (+ funding).
    loss_per_unit = stop_dist + p.entry * fee + p.stop * fee + p.entry * p.funding_pct / 100.0
    qty = risk_amount / loss_per_unit
    notional = qty * p.entry
    margin = notional / p.leverage

    entry_fee = notional * fee
    exit_fee_tp = qty * p.take_profit * fee
    exit_fee_sl = qty * p.stop * fee
    funding_cost = notional * p.funding_pct / 100.0

    gross_profit = qty * tp_dist
    gross_loss = qty * stop_dist
    net_profit = gross_profit - entry_fee - exit_fee_tp - funding_cost
    net_loss = gross_loss + entry_fee + exit_fee_sl + funding_cost

    rr_gross = tp_dist / stop_dist
    rr_net = net_profit / net_loss if net_loss > 0 else float("inf")
    breakeven_winrate = 1.0 / (1.0 + rr_net) if rr_net > 0 else 1.0

    liq = liquidation_price(p.entry, p.leverage, p.mmr_pct, d)
    liq_dist_pct = abs(p.entry - liq) / p.entry * 100.0
    stop_dist_pct = stop_dist / p.entry * 100.0
    # Safe when liquidation is beyond the stop with a 20% buffer.
    liq_beyond_stop = (liq < p.stop) if d == "long" else (liq > p.stop)
    liq_safe = liq_beyond_stop and liq_dist_pct >= stop_dist_pct * 1.2
    denom = stop_dist_pct * 1.2 + p.mmr_pct
    max_safe_leverage = 100.0 / denom if denom > 0 else float("inf")

    return {
        "direction": d,
        "sign": sign,
        "risk_amount": risk_amount,
        "stop_distance": stop_dist,
        "stop_distance_pct": stop_dist_pct,
        "tp_distance_pct": tp_dist / p.entry * 100.0,
        "quantity": qty,
        "notional": notional,
        "margin": margin,
        "margin_exceeds_equity": margin > p.equity,
        "entry_fee": entry_fee,
        "fees_round_trip_tp": entry_fee + exit_fee_tp,
        "funding_cost": funding_cost,
        "gross_profit": gross_profit,
        "gross_loss": gross_loss,
        "net_profit": net_profit,
        "net_loss": net_loss,
        "rr_gross": rr_gross,
        "rr_net": rr_net,
        "breakeven_winrate": breakeven_winrate,
        "liquidation_price": liq,
        "liq_distance_pct": liq_dist_pct,
        "liq_beyond_stop": liq_beyond_stop,
        "liq_safe": liq_safe,
        "max_safe_leverage": max_safe_leverage,
        "account_pct_at_tp": net_profit / p.equity * 100.0,
    }


def format_report(p: TradePlan, r: dict) -> str:
    lines = [
        "=" * 62,
        f" Crypto Futures Position Calculator (Lite)  -  {r['direction'].upper()}",
        "=" * 62,
        f" Account equity          : {p.equity:,.2f}",
        f" Risk per trade          : {p.risk_pct:g}%  = {r['risk_amount']:,.2f}",
        f" Entry / Stop / Target   : {p.entry:g} / {p.stop:g} / {p.take_profit:g}",
        "-" * 62,
        f" Stop distance           : {r['stop_distance']:g}  ({r['stop_distance_pct']:.2f}%)",
        f" Target distance         : {r['tp_distance_pct']:.2f}%",
        f" Position size (units)   : {r['quantity']:.6f}",
        f" Position notional       : {r['notional']:,.2f}",
        f" Leverage / margin       : {p.leverage:g}x  ->  margin {r['margin']:,.2f}",
        "-" * 62,
        f" Reward : Risk (gross)   : {r['rr_gross']:.2f} R",
        f" Reward : Risk (net fees): {r['rr_net']:.2f} R",
        f" Break-even win rate     : {r['breakeven_winrate'] * 100:.1f}%",
        f" Net PnL at take-profit  : +{r['net_profit']:,.2f}  ({r['account_pct_at_tp']:+.2f}% of equity)",
        f" Net PnL at stop-loss    : -{r['net_loss']:,.2f}  (-{r['net_loss'] / p.equity * 100:.2f}% of equity)",
        f" Fees (entry + TP exit)  : {r['fees_round_trip_tp']:,.2f}",
    ]
    if p.funding_pct:
        lines.append(f" Funding cost (estimate) : {r['funding_cost']:,.2f}")
    lines += [
        "-" * 62,
        f" Est. liquidation price  : {r['liquidation_price']:,.2f}  ({r['liq_distance_pct']:.2f}% from entry)",
    ]
    if r["liq_safe"]:
        lines.append(" Liquidation check       : OK - liquidation is beyond the stop-loss")
    elif r["liq_beyond_stop"]:
        lines.append(" Liquidation check       : CAUTION - liquidation is beyond the stop but with little buffer")
    else:
        lines.append(" Liquidation check       : WARNING - liquidation would hit BEFORE the stop-loss!")
    if not r["liq_safe"]:
        lines.append(f" Suggested max leverage  : {int(r['max_safe_leverage'])}x or lower")
    if r["margin_exceeds_equity"]:
        lines.append(" Margin check            : WARNING - required margin exceeds account equity (lower size or raise leverage carefully)")
    if r["rr_net"] < 1.5:
        lines.append(" R:R check               : NOTE - fee-adjusted reward-to-risk is below 1.5R")
    if p.risk_pct > 2:
        lines.append(" Risk check              : NOTE - risking more than 2% per trade compounds drawdowns quickly")
    lines += ["=" * 62, " Educational tool only - not financial advice.", ""]
    return "\n".join(lines)


def _ask(prompt: str, default: float | None = None) -> float:
    while True:
        suffix = f" [{default:g}]" if default is not None else ""
        raw = input(f"{prompt}{suffix}: ").strip().replace(",", "")
        if not raw and default is not None:
            return default
        try:
            return float(raw)
        except ValueError:
            print("  Please enter a number.")


def interactive() -> TradePlan:
    print("Crypto Futures Position Calculator (Lite) - interactive mode")
    return TradePlan(
        equity=_ask("Account equity (USDT)"),
        risk_pct=_ask("Risk per trade (%)", 1.0),
        entry=_ask("Entry price"),
        stop=_ask("Stop-loss price"),
        take_profit=_ask("Take-profit price"),
        leverage=_ask("Leverage", 10.0),
        fee_pct=_ask("Taker fee per side (%)", 0.05),
        mmr_pct=_ask("Maintenance margin rate (%)", 0.5),
        funding_pct=_ask("Expected funding cost (% of notional, 0 if unsure)", 0.0),
    )


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Crypto perpetual futures position size, liquidation and fee-adjusted R:R calculator.",
        epilog="Run without arguments for interactive mode.",
    )
    ap.add_argument("--equity", type=float, help="account equity in USDT")
    ap.add_argument("--risk", type=float, default=1.0, help="risk per trade in %% of equity (default 1)")
    ap.add_argument("--entry", type=float, help="entry price")
    ap.add_argument("--stop", type=float, help="stop-loss price")
    ap.add_argument("--tp", type=float, help="take-profit price")
    ap.add_argument("--leverage", type=float, default=10.0, help="leverage (default 10)")
    ap.add_argument("--fee", type=float, default=0.05, help="taker fee per side in %% (default 0.05)")
    ap.add_argument("--mmr", type=float, default=0.5, help="maintenance margin rate in %% (default 0.5)")
    ap.add_argument("--funding", type=float, default=0.0, help="expected funding cost in %% of notional (default 0)")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    required = [args.equity, args.entry, args.stop, args.tp]
    try:
        if all(v is None for v in required):
            plan = interactive()
        elif any(v is None for v in required):
            print("Error: --equity, --entry, --stop and --tp are all required in command-line mode.", file=sys.stderr)
            return 2
        else:
            plan = TradePlan(args.equity, args.risk, args.entry, args.stop, args.tp,
                             args.leverage, args.fee, args.mmr, args.funding)
    except (EOFError, KeyboardInterrupt):
        print()
        return 1
    errors = validate(plan)
    if errors:
        for e in errors:
            print("Error:", e, file=sys.stderr)
        return 2
    print(format_report(plan, calculate(plan)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
