import re
import pdfplumber


def parse_filing_fields(text: str) -> dict:
    """
    Extract structured MCA-21 fields (CIN, DINs, Capitals, Directors)
    from raw filing text using simple regular expressions.
    """
    clean_text = text or ""

    # Standard 21-character Indian CIN pattern (or demo CINs like AAA-0896 / SYN-DEMO-001)
    cin_matches = re.findall(
        r"\b(?:[UL]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}|SYN-DEMO-\d+|[A-Z]{2,5}-\d{3,6})\b",
        clean_text,
        flags=re.IGNORECASE,
    )

    # 8-character Director Identification Number (DIN, numeric or demo SYNxxxxx)
    din_matches = sorted(
        set(
            re.findall(
                r"\b(?:DIN|Director\s+identification\s+number(?:\s*\(DIN\))?)[:\s#-]*(\d{8}|SYN\d{5})\b",
                clean_text,
                flags=re.IGNORECASE,
            )
        )
    )

    # Authorized/Authorised & Paid-up Capital (supports both US and British spelling)
    auth_cap = None
    paid_cap = None
    auth_match = re.search(
        r"Authori[sz]ed\s+capital(?:\s+of\s+the\s+company[^:\n]*)?[:\s₹Rs.]*([\d,]+(?:\.\d+)?)",
        clean_text,
        flags=re.IGNORECASE,
    )
    if auth_match:
        auth_cap = float(auth_match.group(1).replace(",", ""))

    paid_match = re.search(
        r"Paid[- ]?up\s+capital(?:\s+of\s+the\s+company[^:\n]*)?[:\s₹Rs.]*([\d,]+(?:\.\d+)?)",
        clean_text,
        flags=re.IGNORECASE,
    )
    if paid_match:
        paid_cap = float(paid_match.group(1).replace(",", ""))

    # Director names listed after "Director:" or "Director Name:" on the same line
    director_names = re.findall(
        r"Director(?:\s+Name)?:\s*([A-Za-z][A-Za-z. ]{2,40})",
        clean_text,
        flags=re.IGNORECASE,
    )
    director_names = [name.strip() for name in director_names if name.strip()]

    return {
        "cins_found": [c.upper() for c in dict.fromkeys(cin_matches)],
        "dins_found": din_matches,
        "director_names_found": list(dict.fromkeys(director_names)),
        "authorized_capital": auth_cap,
        "paid_up_capital": paid_cap,
    }


def extract_from_pdf(pdf_path: str) -> dict:
    """
    Extract text and MCA-21 fields from a PDF filing.
    Uses pdfplumber for digital PDFs, and falls back to pytesseract OCR
    if a page is a scanned image and Tesseract is installed.
    """
    pages_text = []
    method = "pdfplumber_text"

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = (page.extract_text() or "").strip()

            # If no digital text is found, try OCR on the rendered page image
            if not text:
                try:
                    import pytesseract

                    pil_image = page.to_image(resolution=200).original
                    ocr_text = pytesseract.image_to_string(pil_image).strip()
                    if ocr_text:
                        text = ocr_text
                        method = "tesseract_ocr"
                except Exception:
                    # Tesseract binary is optional; keep going gracefully
                    pass

            if text:
                pages_text.append(text)

    full_text = "\n\n".join(pages_text)
    if not full_text:
        method = "no_text_extracted"

    fields = parse_filing_fields(full_text)

    return {
        "extraction_method": method,
        "page_count": len(pages_text),
        "raw_text_preview": full_text[:1500],
        "fields": fields,
    }
