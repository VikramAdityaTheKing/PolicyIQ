# PolicyIQ
### Payer Policy Intelligence AI — Proof of Concept

Built as a demonstration for Cotiviti's Temp Intern GenAI Sci assessment.
Addresses Topic 3: Content Management in Health Care.

---

## What It Does

PolicyIQ is a two-mode payer policy intelligence tool powered by Google Gemini.

**Mode 1: Payer Policy Decoder**
Paste, or upload, any payer medical policy document. PolicyIQ extracts every coverage
condition as a structured checklist: plain-English rules, exact documentation required,
codes affected, rule type (Required Condition, Exclusion, Frequency Limit, Prior Auth),
denial risk if missing, explicit exclusions, frequency limits, and a billing alert. Mode 1
closes with a Pre-Submission Compliance Checklist a coder can literally check off before
submitting any claim under that policy, with critical items flagged.

**Mode 2: Claim Denial Risk Scorer**
Paste, or upload, a clinical note and the codes you plan to submit. PolicyIQ scores each
code 1-10 on denial likelihood *before* submission, identifies the specific documentation
gap behind each score, and suggests exact language a physician could add to the note to
close that gap. Returns an overall claim risk level and a recommended pre-submission action.

## Document Upload

Both modes accept direct text entry or file upload (PDF, DOCX, TXT, PNG, JPG):
- PDF and DOCX with a real text layer are read directly, no OCR needed.
- Scanned PDFs and image files fall back to OCR automatically (requires Tesseract OCR
  and Poppler installed on the host machine — see Setup below).
- Sample text cases remain available in both modes via the dropdown for instant testing
  without needing a file.

## Example Files

The `/examples` folder contains four ready-to-use test files, two per mode, in mixed
PDF and DOCX format to exercise both extraction paths:

| File | Mode | Format | Use |
|---|---|---|---|
| `mode1_example_lumbar_mri_policy.pdf` | 1 | PDF | Diagnostic imaging coverage policy |
| `mode1_example_bariatric_surgery_policy.docx` | 1 | DOCX | Surgical services coverage policy |
| `mode2_example_knee_note.pdf` | 2 | PDF | Clinical note, conservative management |
| `mode2_example_claim_worksheet.docx` | 2 | DOCX | Claim code worksheet with added codes |

Upload any of these directly into the matching mode to test the file-extraction path
end to end.

## Setup

1. Get a free Gemini API key at [aistudio.google.com](https://aistudio.google.com)

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional, for scanned PDF / image OCR only) Install system binaries:
   - **Tesseract OCR**: [UB-Mannheim Windows build](https://github.com/UB-Mannheim/tesseract/wiki), add to PATH
   - **Poppler**: [Windows release](https://github.com/oschwartz10612/poppler-windows/releases), add `Library/bin` to PATH

   Text-layer PDFs, DOCX, and TXT files work without either of these.

4. Run the app:
```bash
streamlit run policyiq_app.py
```

5. Enter your Gemini API key in the sidebar. Gemini 3 Flash Preview is selected by
   default when available.

## Product Roadmap

This POC demonstrates two core capabilities. Two additional roadmap items are visible
as locked cards in the sidebar (Prior Auth Checklist Builder, Authorization Denial
Pattern Analyzer), available for discussion in the interview.

## Stack

- Python 3.10+
- Streamlit (UI)
- Google Gemini, live model selector (Pandas for data display)
- pdfplumber, python-docx (text extraction)
- pytesseract, pdf2image, Pillow (OCR fallback for scanned documents)

---

*Prototype only. Not intended for clinical, legal, or billing use without licensed review.*
