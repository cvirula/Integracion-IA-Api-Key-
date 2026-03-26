from __future__ import annotations

from io import BytesIO
from typing import Optional

import pdfplumber
from PIL import Image

from app.models import ToolResult


class TextExtractionResult(ToolResult):
    text: str = ""


def _is_pdf(filename: str, content_type: Optional[str]) -> bool:
    filename = (filename or "").lower()
    content_type = (content_type or "").lower()
    return filename.endswith(".pdf") or content_type.startswith("application/pdf")


def _is_image(filename: str, content_type: Optional[str]) -> bool:
    filename = (filename or "").lower()
    content_type = (content_type or "").lower()
    return filename.endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp")) or content_type.startswith("image/")


def _clean_text(text: str) -> str:
    # Normalizamos espacios para que el clasificador/LLM trabajen mejor.
    return " ".join((text or "").replace("\x00", " ").split())


async def extractor_extract_text(
    *,
    file_bytes: bytes,
    filename: str,
    content_type: Optional[str],
) -> TextExtractionResult:
    """
    Tool 1: extracción de texto (parser PDF o OCR en imágenes).
    """
    try:
        if _is_pdf(filename, content_type):
            with pdfplumber.open(BytesIO(file_bytes)) as pdf:
                pages = []
                for page in pdf.pages:
                    try:
                        pages.append(page.extract_text() or "")
                    except Exception:
                        # Si una página falla, continuamos con las otras.
                        continue
                text = _clean_text("\n".join(pages))
                if not text:
                    return TextExtractionResult(
                        success=False,
                        error="No se pudo extraer texto del PDF (posible PDF escaneado sin OCR).",
                        warnings=["El PDF no contiene texto seleccionable o el parser falló."],
                    )
                return TextExtractionResult(success=True, text=text)

        if _is_image(filename, content_type):
            image = Image.open(BytesIO(file_bytes))
            try:
                import pytesseract

                text = pytesseract.image_to_string(image)
                text = _clean_text(text)
                if not text:
                    return TextExtractionResult(
                        success=False,
                        error="OCR no produjo texto legible desde la imagen.",
                        warnings=["La imagen puede estar borrosa o el OCR falló."],
                    )
                return TextExtractionResult(success=True, text=text)
            except Exception as e:
                return TextExtractionResult(
                    success=False,
                    error=f"OCR no disponible en el sistema: {e}",
                    warnings=["Instala Tesseract OCR si quieres usar OCR para imágenes."],
                )

        return TextExtractionResult(
            success=False,
            error="Formato de archivo no soportado. Se requiere PDF o imagen.",
            warnings=["Tipos soportados: PDF, PNG, JPG, JPEG, BMP, WEBP."],
        )

    except Exception as e:
        return TextExtractionResult(success=False, error=f"Error procesando archivo: {e}")

