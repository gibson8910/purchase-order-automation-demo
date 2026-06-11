#!/usr/bin/env python3
"""
Purchase Order Automation Tool

Converts plain-text SKU + QTY input into structured purchase order data.
Handles duplicate merging, validation, and formatted output.

Usage:
    python3 po_generator.py <input_file>
    python3 po_generator.py --stdin
    echo "SKU-001 (5)" | python3 po_generator.py --stdin
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from collections import defaultdict


def parse_line(line: str) -> tuple[str, int] | None:
    """Parse a single input line: 'SKU_CODE (QTY)' or 'SKU_CODE QTY'."""
    line = line.strip()
    if not line or line.startswith("#"):
        return None

    # Match "SKU-001 (12)" or "SKU-001 12"
    match = re.match(r"^([A-Za-z0-9\-_]+)\s*[\(]?\s*(\d+)\s*[\)]?", line)
    if not match:
        return None

    sku = match.group(1).strip().upper()
    qty = int(match.group(2))
    return sku, qty


def validate_sku(sku: str) -> list[str]:
    """Validate SKU format. Returns list of warnings."""
    warnings = []
    if len(sku) < 3:
        warnings.append(f"Short SKU: '{sku}' — verify this is correct")
    if not re.match(r"^[A-Z0-9][A-Z0-9\-_]*$", sku):
        warnings.append(f"Unusual SKU format: '{sku}'")
    return warnings


def generate_po_id() -> str:
    """Generate a unique PO identifier."""
    now = datetime.now(timezone.utc)
    return f"PO-{now.strftime('%Y%m%d')}-{now.strftime('%H%M%S')[-3:]}"


def process_input(lines: list[str]) -> dict:
    """Process raw input lines into structured PO data."""
    items: dict[str, int] = defaultdict(int)
    warnings: list[str] = []
    parse_errors: list[str] = []

    for i, line in enumerate(lines, 1):
        result = parse_line(line)
        if result is None:
            if line.strip():
                parse_errors.append(f"Line {i}: Could not parse '{line.strip()}'")
            continue

        sku, qty = result

        if qty <= 0:
            warnings.append(f"Zero/negative quantity for {sku} on line {i} — skipped")
            continue

        if qty > 1000:
            warnings.append(f"Large quantity ({qty}) for {sku} — double-check")

        if sku in items:
            warnings.append(f"Duplicate SKU merged: {sku}")

        items[sku] += qty
        warnings.extend(validate_sku(sku))

    # Build output
    item_list = [
        {"sku": sku, "quantity": qty, "unit": "unit"}
        for sku, qty in sorted(items.items())
    ]

    return {
        "po_id": generate_po_id(),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": item_list,
        "total_units": sum(qty for _, qty in items.items()),
        "unique_skus": len(items),
        "warnings": warnings,
        "parse_errors": parse_errors,
    }


def format_output(data: dict) -> str:
    """Pretty-print the PO summary."""
    sep = "=" * 50
    lines = [
        sep,
        f"PURCHASE ORDER: {data['po_id']}",
        f"Generated: {data['generated_at']}",
        sep,
        f"{'SKU':<20} {'QTY':>6}  {'UNIT':<6}",
        "-" * 36,
    ]

    for item in data["items"]:
        lines.append(f"{item['sku']:<20} {item['quantity']:>6}  {item['unit']:<6}")

    lines.append("-" * 36)
    lines.append(f"{'TOTAL':<20} {data['total_units']:>6}  units")
    lines.append(f"{'Unique SKUs':<20} {data['unique_skus']:>6}")
    lines.append(sep)

    if data["warnings"]:
        lines.append("\nWARNINGS:")
        for w in data["warnings"]:
            lines.append(f"  ! {w}")

    if data["parse_errors"]:
        lines.append("\nPARSE ERRORS:")
        for e in data["parse_errors"]:
            lines.append(f"  X {e}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Convert SKU+QTY text into structured PO data."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Input file path (one SKU+QTY per line)",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read from stdin instead of file",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output JSON only (no summary)",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Write JSON output to file",
    )
    args = parser.parse_args()

    # Read input
    if args.stdin or not args.input:
        print("Paste SKU+QTY lines (one per line), then Ctrl+D:\n", file=sys.stderr)
        raw = sys.stdin.read()
    else:
        with open(args.input) as f:
            raw = f.read()
    # Filter out comment lines and blank lines before processing
    lines = [l for l in raw.splitlines() if l.strip() and not l.strip().startswith("#")]

    if not lines:
        print("Error: No input provided.", file=sys.stderr)
        sys.exit(1)

    # Process
    data = process_input(lines)

    # Output
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print(format_output(data))

    if args.output:
        with open(args.output, "w") as f:
            json.dump(data, f, indent=2)
        print(f"\nJSON written to: {args.output}", file=sys.stderr)

    # Exit with warning code if issues found
    if data["parse_errors"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
