"""Document parser tool - extracts text and key fields from uploaded PDFs/images."""
import re
import os
import tempfile


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        return text.strip()
    except ImportError:
        try:
            import pdfplumber
            import io
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                return "\n".join(page.extract_text() or "" for page in pdf.pages)
        except ImportError:
            return "PDF parsing library not available. Please install PyMuPDF: pip install pymupdf"
    except Exception as e:
        return f"Error parsing PDF: {str(e)}"


def extract_bill_details_from_text(text: str) -> dict:
    """
    Use regex heuristics to extract key fields from bill text.
    Returns a dict of extracted fields.
    """
    extracted = {}

    # Total amount patterns
    amount_patterns = [
        r"(?:total|grand total|net payable|amount payable)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{2})?)",
        r"(?:bill amount)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{2})?)",
    ]
    for pat in amount_patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            extracted["total_bill_amount"] = m.group(1).replace(",", "")
            break

    # Hospital name
    hosp_m = re.search(r"(?:hospital|clinic|medical centre)[:\s]*([A-Za-z\s]+(?:Hospital|Clinic|Centre|Medical)?)", text, re.IGNORECASE)
    if hosp_m:
        extracted["hospital_name"] = hosp_m.group(1).strip()[:60]

    # Patient name
    pat_m = re.search(r"(?:patient name|patient)[:\s]+([A-Za-z\s]+)", text, re.IGNORECASE)
    if pat_m:
        extracted["patient_name"] = pat_m.group(1).strip()[:40]

    # Admission date
    date_m = re.search(r"(?:admission date|date of admission)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})", text, re.IGNORECASE)
    if date_m:
        extracted["admission_date_raw"] = date_m.group(1)

    # Discharge date
    dis_m = re.search(r"(?:discharge date|date of discharge)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})", text, re.IGNORECASE)
    if dis_m:
        extracted["discharge_date_raw"] = dis_m.group(1)

    # Diagnosis
    diag_m = re.search(r"(?:diagnosis|primary diagnosis|icd)[:\s]+([A-Za-z0-9\s,\-]+)", text, re.IGNORECASE)
    if diag_m:
        extracted["diagnosis"] = diag_m.group(1).strip()[:100]

    extracted["raw_text_preview"] = text[:500]
    return extracted
