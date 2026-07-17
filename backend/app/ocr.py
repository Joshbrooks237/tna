"""Text extraction from uploaded documents.

Strategy:
- PDFs: try to read embedded text first (fast, exact). If a page has little or
  no text, render it to an image and run OCR (tesseract).
- Images: run OCR directly.

Requires the `tesseract` binary on the system PATH. If OCR is unavailable the
functions degrade gracefully and report that no text could be extracted rather
than inventing content.
"""
import io

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover
    fitz = None

try:
    import pytesseract
    from PIL import Image
except Exception:  # pragma: no cover
    pytesseract = None
    Image = None


def _ocr_image_bytes(data: bytes) -> str:
    if pytesseract is None or Image is None:
        return ""
    try:
        img = Image.open(io.BytesIO(data))
        return pytesseract.image_to_string(img)
    except Exception:
        return ""


def extract_from_pdf(path: str) -> tuple[str, bool]:
    """Return (text, ocr_used)."""
    if fitz is None:
        return "", False
    ocr_used = False
    parts: list[str] = []
    try:
        doc = fitz.open(path)
    except Exception:
        return "", False
    for page in doc:
        text = page.get_text().strip()
        if len(text) < 25:  # likely a scanned page -> OCR it
            try:
                pix = page.get_pixmap(dpi=200)
                ocr_text = _ocr_image_bytes(pix.tobytes("png"))
                if ocr_text.strip():
                    ocr_used = True
                    text = ocr_text
            except Exception:
                pass
        if text.strip():
            parts.append(text)
    doc.close()
    return "\n\n".join(parts), ocr_used


def extract_from_image(path: str) -> tuple[str, bool]:
    try:
        with open(path, "rb") as f:
            data = f.read()
    except Exception:
        return "", False
    text = _ocr_image_bytes(data)
    return text, bool(text.strip())


def extract_text(path: str, mime_type: str) -> tuple[str, bool]:
    lower = path.lower()
    if lower.endswith(".pdf") or (mime_type and "pdf" in mime_type):
        return extract_from_pdf(path)
    if lower.endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".gif", ".webp")):
        return extract_from_image(path)
    if lower.endswith((".txt", ".md")):
        try:
            with open(path, "r", errors="ignore") as f:
                return f.read(), False
        except Exception:
            return "", False
    # unknown type: attempt image OCR as a fallback
    return extract_from_image(path)
