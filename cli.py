"""Altman Z-Score CLI.

    python cli.py --demo
    python cli.py --json firm.json --model private
"""
from __future__ import annotations

import argparse
import json
from dataclasses import fields

from altman import Financials, MODELS, compute_z


def _load(path: str) -> Financials:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    names = {f.name for f in fields(Financials)}
    return Financials(**{k: v for k, v in data.items() if k in names})


def _print(fin: Financials, model: str):
    res = compute_z(fin, model)
    print(f"=== Altman Z-Score ({model}) ===")
    print(MODELS[model].description)
    for k, v in res.components.items():
        print(f"  {k:10} {v:8.3f}")
    print(f"\nZ = {res.z_score:.3f}  ->  {res.zone.upper()}")
    print(f"(safe >= {res.safe_threshold}, distress < {res.distress_threshold})\n")


def _demo():
    healthy = Financials(
        working_capital=400, retained_earnings=600, ebit=300, total_assets=2000,
        total_liabilities=700, sales=2400, market_value_equity=1800,
        book_value_equity=1300,
    )
    weak = Financials(
        working_capital=-150, retained_earnings=-200, ebit=20, total_assets=2000,
        total_liabilities=1750, sales=1100, market_value_equity=300,
        book_value_equity=250,
    )
    print(">> Healthy firm\n")
    _print(healthy, "original")
    print(">> Distressed firm\n")
    _print(weak, "original")
    _print(weak, "private")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Altman Z-Score calculator")
    parser.add_argument("--json", help="path to a financials JSON file")
    parser.add_argument("--model", default="original", choices=list(MODELS),
                        help="model variant (default: original)")
    parser.add_argument("--demo", action="store_true", help="run worked examples")
    args = parser.parse_args(argv)

    if args.json:
        _print(_load(args.json), args.model)
    elif args.demo:
        _demo()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
