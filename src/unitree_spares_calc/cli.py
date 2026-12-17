"""CLI entrypoint for unitree-actuator-lidar-spare-parts-lifecycle-calc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .calculator import DEFAULT_DEMO_FLEET, SparesLifecycleReport, calculate_spares_lifecycle


def _format_report(report: SparesLifecycleReport) -> str:
    lines = [
        f"Unitree Fleet Spare-Parts Lifecycle Audit [{report.status}]",
        f"  Fleet / Platform : {report.fleet_id} | {report.platform.upper()} x {report.fleet_size} units",
        (
            f"  User-Quoted TCO  : annual_spares={report.quoted_annual_spares_usd:,.2f} USD"
            f" | 48pt_alt={report.preowned_alt_spares_usd:,.2f} USD"
            f" (savings={report.preowned_savings_usd:,.2f} USD) | custom_quote_lines={report.custom_quote_only_lines}"
        ),
    ]
    for sub in report.subsystems:
        price_str = "custom_quote_only" if sub.quoted_annual_usd is None else f"${sub.quoted_annual_usd:,.2f}"
        lines.append(
            f"  - {sub.subsystem:14s}: annual={sub.projected_annual_replacements} | buf={sub.recommended_shelf_buffer}"
            f" | on_hand={sub.on_hand} | deficit={sub.deficit} | quote={price_str}"
        )
    if not report.findings:
        lines.append("  Checks           : ALL SPARES BUFFERS STOCKED (0 warnings, 0 blockers)")
    else:
        for item in report.findings:
            lines.append(f"  [{item.severity:6s}] {item.code}: {item.message}")
            lines.append(f"           Fix: {item.remediation}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-spares-calc",
        description="Zero-dependency Unitree G1/R1/Go2/B2 spare-parts lifecycle & TCO calculator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd_name in ("demo", "audit"):
        cmd = sub.add_parser(cmd_name)
        if cmd_name == "audit":
            cmd.add_argument("manifest", type=Path, help="Path to JSON fleet spares manifest")
        cmd.add_argument("--json", action="store_true", help="Emit structured JSON report")
        cmd.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = dict(DEFAULT_DEMO_FLEET) if args.command == "demo" else json.loads(args.manifest.read_text(encoding="utf-8"))
        report = calculate_spares_lifecycle(payload)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(_format_report(report))

    if report.status == "REJECT":
        return 1
    if args.strict and report.status == "WARN":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
