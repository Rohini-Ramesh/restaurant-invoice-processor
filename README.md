# 🍽️ Restaurant Invoice Processor

**Author:** Rohini Ramesh | [GitHub](https://github.com/Rohini-Ramesh) | [LinkedIn](https://linkedin.com/in/rohiniramesh)

An AI-powered automation tool that extracts structured, R365-ready data from restaurant vendor invoices using the Claude API — eliminating manual data entry and protecting the 10-day financial close.

---

## 🧩 Problem Statement

Restaurant accounting firms handle hundreds of vendor invoices weekly across multiple client locations. Each invoice arrives in a different format from suppliers like Sysco, US Foods, and local vendors.

Staff currently:
- Manually read each invoice
- Decide which GL category each line item belongs to
- Hand-enter every line into Restaurant365 (R365)

This process is **slow, inconsistent, and error-prone** — and it directly threatens the ability to close books within 10 days.

---

## ✅ Solution

This tool sends raw invoice text to **Claude (Anthropic)** with a carefully engineered system prompt that instructs it to behave as a restaurant accounting assistant.

Claude returns structured JSON containing:
- Vendor details and invoice metadata
- Line items with GL categories from a standard restaurant chart of accounts
- A **confidence score** per line item (flags anything below 0.8 for human review)
- An **anomalies list** highlighting high-value items, missing fields, or ambiguous categories
- An `r365_ready` flag indicating whether the invoice can be imported without human intervention

---

## 📁 Project Structure

```
restaurant-invoice-processor/
├── invoice_processor.py              # Core Python script
├── Restaurant_Invoice_Processor.ipynb  # Google Colab notebook (run in browser)
├── sample_invoice.txt                # Sample Sysco invoice for testing
├── output_sample.json                # Example R365-ready JSON output
└── README.md
```

---

## 🚀 How to Run (Google Colab — No Installation Needed)

1. Open [Google Colab](https://colab.research.google.com)
2. Upload `Restaurant_Invoice_Processor.ipynb`
3. In Step 2, paste your Anthropic API key
4. Run all cells top to bottom
5. View the report and the saved `output_sample.json`

---

## 📊 Sample Output

Given this input:
```
SYSCO FOODS | Invoice #SYS-2024-08841
Chicken Breast (5 cases) - $92.50
Commercial Fryer Repair Parts - $1,250.00
...
```

Claude returns:
```json
{
  "vendor_name": "SYSCO FOODS",
  "invoice_date": "2026-06-01",
  "line_items": [
    {
      "description": "Chicken Breast (10 lbs x 5 cases)",
      "total": 92.50,
      "gl_category": "Food Cost",
      "confidence": 0.99
    },
    {
      "description": "Commercial Fryer Repair Parts",
      "total": 1250.00,
      "gl_category": "Repairs & Maintenance",
      "confidence": 0.91
    }
  ],
  "anomalies": [
    "High-value line item: Commercial Fryer Repair Parts - $1,250.00 — recommend human review"
  ],
  "r365_ready": true
}
```

---

## 💡 Impact

| Without Automation | With This Tool |
|---|---|
| Staff reads every invoice manually | Claude extracts all fields instantly |
| GL categories assigned from memory | Consistent categorization every time |
| Errors caught at month-end | Anomalies flagged immediately |
| 20–30 min per invoice batch | Seconds per invoice |
| Delays the 10-day close | Protects the 10-day close |

---

## 🗺️ Roadmap / Next Steps

- [ ] Connect **Factura.ai** to auto-extract text from PDF invoices
- [ ] Build **n8n workflow** to trigger on new invoice emails automatically
- [ ] Push validated JSON directly to **Restaurant365 via API**
- [ ] Add **multi-location routing** (client ID → correct R365 entity)
- [ ] Build a **Notion dashboard** tracking automation performance weekly

---

## 🔐 Prompt Version Control

System prompt versions are tracked in `invoice_processor.py`:

| Version | Change |
|---|---|
| v1.0 | Initial extraction — vendor, date, line items |
| v1.1 | Added confidence scoring, anomaly flagging, R365-ready GL categories |

---

## 🛠️ Tech Stack

- **Claude API** (Anthropic) — AI extraction engine
- **Python** — Core scripting
- **Google Colab** — Browser-based execution
- **GitHub** — Version control for code and prompt assets
- **Restaurant365** — Target import system

---

*Built as a practical demonstration of AI-driven accounting automation for restaurant operations.*
