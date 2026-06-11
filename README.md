# Purchase Order Automation Tool

**Turn messy SKU+QTY text into structured purchase order data.**

---

## Problem

Small e-commerce teams often type purchase orders manually:
- Copy SKU codes from spreadsheets
- Look up supplier codes
- Calculate quantities
- Format into a supplier-ready document
- Repeat for every restock cycle

This is slow, error-prone, and wastes operations time.

---

## Solution

A simple automation script that:

1. Accepts plain text input: `SKU_CODE (QTY)` one per line
2. Validates SKU format and quantity
3. Generates structured PO output (JSON + human-readable summary)
4. Flags potential issues (duplicate SKUs, unusual quantities)

**Input → 30 seconds. Output → ready for review in under 1 second.**

---

## How It Works

```
User types:
  SHAMPOO-001 (12)
  CONDI-002 (8)
  WIPES-003 (24)

Script outputs:
  - Validated line items
  - Grouped by supplier (if configured)
  - Total units
  - PO summary ready for human review
```

No API keys. No external services. Just a script that removes the boring part of PO creation.

---

## Tech Stack

- **Language:** Python 3
- **Libraries:** json, re, argparse (stdlib only)
- **Input:** Plain text, stdin, or file
- **Output:** JSON + formatted terminal output

---

## Usage

```bash
# From a file
python3 po_generator.py sample_input.txt

# From stdin (paste SKUs, then Ctrl+D)
python3 po_generator.py --stdin

# With supplier mapping
python3 po_generator.py sample_input.txt --suppliers suppliers.json
```

---

## Example

**Input** (`sample_input.txt`):
```
SHAMPOO-001 (12)
CONDI-002 (8)
WIPES-003 (24)
TREAT-004 (5)
SHAMPOO-001 (6)
```

**Output** (`sample_output.json`):
```json
{
  "po_id": "PO-20260611-001",
  "generated_at": "2026-06-11T10:30:00",
  "items": [
    {"sku": "SHAMPOO-001", "quantity": 18, "unit": "unit"},
    {"sku": "CONDI-002", "quantity": 8, "unit": "unit"},
    {"sku": "WIPES-003", "quantity": 24, "unit": "unit"},
    {"sku": "TREAT-004", "quantity": 5, "unit": "unit"}
  ],
  "total_units": 55,
  "warnings": ["Duplicate SKU merged: SHAMPOO-001"]
}
```

---

## Real-World Context

Built after seeing operations teams spend 20+ minutes per PO manually typing SKU codes and quantities into supplier forms. This tool reduces that to copy-paste → review → send.

---

## What I'd Add Next

- Supplier catalog lookup (SKU → supplier mapping)
- CSV export for QuickBooks/Bukku import
- Web UI for non-technical users
- Slack/Telegram bot integration ("/po SHAMPOO-001 12, CONDI-002 8")

---

## Portfolio Note

This is a sanitized demo version. The production version handles additional business rules, supplier-specific formats, and approval workflows — those details are proprietary.
