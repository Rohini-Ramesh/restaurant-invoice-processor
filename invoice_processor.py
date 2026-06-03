"""
Restaurant Invoice Processor
------------------------------
Author: Rohini Ramesh
GitHub: https://github.com/Rohini-Ramesh

Problem Statement:
    Restaurant accounting firms like BTBK handle hundreds of vendor invoices
    weekly across multiple client locations. Each invoice arrives in a different
    format from suppliers like Sysco, US Foods, and local vendors. Staff manually
    read, categorize, and enter each line item into Restaurant365 (R365) —
    a slow, error-prone process that delays the 10-day financial close.

Solution:
    This tool uses Claude (Anthropic) to automatically extract structured data
    from raw invoice text. It identifies the vendor, date, line items, amounts,
    and suggests a General Ledger (GL) category for each line item based on
    standard restaurant chart of accounts. It also flags anomalies (missing
    fields, unusually high amounts) with a confidence score, so humans only
    review exceptions — not every single line.

Output:
    Clean, structured JSON ready to be imported into Restaurant365 (R365),
    eliminating manual data entry and accelerating the monthly close process.
"""

import anthropic
import json
import os
from datetime import datetime


# ── System Prompt ──────────────────────────────────────────────────────────────
# This is the instruction set we give Claude before sending any invoice.
# Think of it as training Claude to behave like a restaurant accounting assistant.
# Version: 1.1
# Changelog:
#   v1.0 - Initial prompt, basic extraction
#   v1.1 - Added confidence scoring, anomaly flagging, R365-ready GL categories

SYSTEM_PROMPT = """
You are an accounting assistant specializing in restaurant financials.

When given a vendor invoice, extract the following fields:
- vendor_name: Name of the supplier
- invoice_number: Invoice ID or reference number
- invoice_date: Date of the invoice (YYYY-MM-DD format)
- due_date: Payment due date if present (YYYY-MM-DD format), else null
- line_items: A list of items, each containing:
    - description: What was purchased
    - quantity: How many units
    - unit_price: Price per unit
    - total: Line total
    - gl_category: Suggested General Ledger category from this list only:
        [Food Cost, Beverage Cost, Paper & Supplies, Repairs & Maintenance,
         Utilities, Cleaning Supplies, Linen & Uniforms, Equipment,
         Marketing, Office Supplies, Other]
    - confidence: A score from 0.0 to 1.0 indicating your confidence in the gl_category
- invoice_total: Total amount of the invoice
- anomalies: A list of any issues found (missing fields, unusually high amounts,
             date mismatches, duplicate line items, etc.)
- r365_ready: true if all required fields are present and confident, false otherwise

Rules:
- If any required field is missing or ambiguous, add it to anomalies
- Flag any line item with confidence below 0.8 in anomalies
- Flag any line item total exceeding $1000 as a high-value anomaly for human review
- Always return ONLY valid JSON. No explanation, no markdown, no preamble.
"""


# ── Sample Invoice ─────────────────────────────────────────────────────────────
# This simulates a real vendor invoice arriving as plain text.
# In production this would be parsed from a PDF using a tool like Factura.ai.

SAMPLE_INVOICE = """
SYSCO FOODS
Invoice #: SYS-2024-08841
Invoice Date: June 1, 2026
Due Date: June 15, 2026
Bill To: The Smoked Taco - Madison, WI

Items:
1. Chicken Breast (10 lbs x 5 cases) - $18.50/case - Total: $92.50
2. Roma Tomatoes (25 lbs) - $1.20/lb - Total: $30.00
3. Corn Tortillas (200 count x 3 packs) - $12.00/pack - Total: $36.00
4. Commercial Fryer Repair Parts - Total: $1,250.00
5. Paper To-Go Bags (500 count) - $0.08/bag - Total: $40.00
6. Hand Sanitizer (12 bottles) - $4.50/bottle - Total: $54.00
7. Avocados (case of 48) - $45.00/case - Total: $45.00

Invoice Total: $1,547.50
"""


# ── Core Function ──────────────────────────────────────────────────────────────

def process_invoice(invoice_text: str, api_key: str) -> dict:
    """
    Sends a raw invoice to Claude and returns structured JSON.

    Args:
        invoice_text: Raw invoice as a string (from PDF parser or email)
        api_key: Your Anthropic API key

    Returns:
        Parsed invoice as a Python dictionary, R365-ready
    """

    client = anthropic.Anthropic(api_key=api_key)

    print("\n📄 Sending invoice to Claude for processing...\n")

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",  # Fast and cost-efficient for structured extraction
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Please process this invoice:\n\n{invoice_text}"
            }
        ]
    )

    raw_response = message.content[0].text

    # Parse the JSON response from Claude
    try:
        parsed = json.loads(raw_response)
    except json.JSONDecodeError:
        # If Claude returned something unexpected, wrap it for debugging
        parsed = {"error": "Failed to parse Claude response", "raw": raw_response}

    return parsed


# ── Report Printer ─────────────────────────────────────────────────────────────

def print_report(result: dict):
    """Prints a human-readable summary of the processed invoice."""

    print("=" * 60)
    print("        BTBK INVOICE PROCESSING REPORT")
    print("=" * 60)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return

    print(f"🏪 Vendor        : {result.get('vendor_name', 'N/A')}")
    print(f"🔢 Invoice #      : {result.get('invoice_number', 'N/A')}")
    print(f"📅 Invoice Date  : {result.get('invoice_date', 'N/A')}")
    print(f"📅 Due Date      : {result.get('due_date', 'N/A')}")
    print(f"💰 Total Amount  : ${result.get('invoice_total', 0):,.2f}")
    print(f"✅ R365 Ready    : {result.get('r365_ready', False)}")

    print("\n── Line Items ──────────────────────────────────────────")
    for i, item in enumerate(result.get("line_items", []), 1):
        confidence = item.get("confidence", 0)
        flag = "⚠️ " if confidence < 0.8 else "✅"
        print(f"\n  {i}. {item.get('description', 'N/A')}")
        print(f"     Amount   : ${item.get('total', 0):,.2f}")
        print(f"     GL Cat   : {item.get('gl_category', 'N/A')} {flag}")
        print(f"     Confidence: {confidence:.0%}")

    anomalies = result.get("anomalies", [])
    if anomalies:
        print("\n── ⚠️  Anomalies Detected ───────────────────────────────")
        for a in anomalies:
            print(f"  • {a}")
    else:
        print("\n✅ No anomalies detected.")

    print("\n" + "=" * 60)
    print("  Full JSON output saved to: output_sample.json")
    print("=" * 60)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    # Load API key from environment variable (never hardcode keys!)
    api_key = os.environ.get("ANTHROPIC_API_KEY")

    if not api_key:
        print("❌ Error: ANTHROPIC_API_KEY not set.")
        print("   In Colab, run: import os; os.environ['ANTHROPIC_API_KEY'] = 'your-key-here'")
        return

    # Process the sample invoice
    result = process_invoice(SAMPLE_INVOICE, api_key)

    # Print human-readable report
    print_report(result)

    # Save full JSON output
    with open("output_sample.json", "w") as f:
        json.dump(result, f, indent=2)

    print("\n✅ Done! Check output_sample.json for the full R365-ready data.")


if __name__ == "__main__":
    main()
