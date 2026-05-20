"""
modules/pdf_extractor.py

PDF Text Extraction Module
──────────────────────────
Extracts readable text from uploaded PDF files using PyMuPDF (fitz).
Falls back to pdfplumber if fitz is unavailable.

This module handles the "Input Processing" layer of the system.
"""

import os


def extract_text_from_pdf(filepath: str) -> str:
    """
    Extract all text content from a PDF file.
    
    Strategy:
    1. Try PyMuPDF (fitz) — fast, accurate
    2. Fallback to pdfplumber — slower but robust
    3. Fallback to pypdf — basic extraction
    
    Args:
        filepath: Absolute path to the PDF file
    
    Returns:
        Extracted text as a single string
    
    Raises:
        ValueError: If file is not readable or has no extractable text
        FileNotFoundError: If the file doesn't exist
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"PDF not found: {filepath}")

    extracted_text = ''

    # ── Method 1: PyMuPDF (fitz) ──────────────────────────────────────────────
    try:
        # pyrefly: ignore [missing-import]
        import fitz  # pip install pymupdf

        doc = fitz.open(filepath)
        pages_text = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            page_text = page.get_text("text")  # Extract plain text
            if page_text.strip():
                pages_text.append(page_text)

        doc.close()
        extracted_text = '\n'.join(pages_text)

        if extracted_text.strip():
            return clean_text(extracted_text)

    except ImportError:
        pass  # Fallback to next method
    except Exception:
        pass  # Fallback to next method

    # ── Method 2: pdfplumber ──────────────────────────────────────────────────
    try:
        # pyrefly: ignore [missing-import]
        import pdfplumber  # pip install pdfplumber

        with pdfplumber.open(filepath) as pdf:
            pages_text = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pages_text.append(text)
            extracted_text = '\n'.join(pages_text)

        if extracted_text.strip():
            return clean_text(extracted_text)

    except ImportError:
        pass
    except Exception:
        pass

    # ── Method 3: pypdf ───────────────────────────────────────────────────────
    try:
        # pyrefly: ignore [missing-import]
        from pypdf import PdfReader  # pip install pypdf

        reader = PdfReader(filepath)
        pages_text = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages_text.append(text)
        extracted_text = '\n'.join(pages_text)

        if extracted_text.strip():
            return clean_text(extracted_text)

    except ImportError:
        pass
    except Exception:
        pass

    # ── All methods failed ────────────────────────────────────────────────────
    if not extracted_text.strip():
        raise ValueError(
            "Could not extract text from PDF. "
            "The file may be scanned/image-based or password protected. "
            "Please copy-paste the text directly instead."
        )

    return clean_text(extracted_text)


def clean_text(text: str) -> str:
    """
    Clean and normalize extracted text.
    
    - Remove excessive whitespace
    - Remove non-printable characters
    - Normalize line breaks
    
    Args:
        text: Raw extracted text
    
    Returns:
        Cleaned text string
    """
    import re

    # Replace multiple spaces with single space
    text = re.sub(r'[ \t]+', ' ', text)

    # Replace multiple newlines with double newline (paragraph breaks)
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove non-printable characters (keep standard ASCII + unicode letters)
    text = re.sub(r'[^\x20-\x7E\u00A0-\uFFFF\n]', '', text)

    return text.strip()
