from __future__ import annotations

from typing import Optional

from app.models import ToolResult


class DocumentClassificationResult(ToolResult):
    document_type: str = "medical_document"
    confidence: float = 0.2


def classify_document(text: str, *, filename: Optional[str] = None) -> DocumentClassificationResult:
    """
    Tool 2: clasificación del documento (heurística).
    """
    t = (text or "").lower()
    if not t.strip():
        return DocumentClassificationResult(
            success=False,
            error="Texto vacío: no se pudo clasificar el documento.",
            warnings=["El extractor no devolvió contenido suficiente."],
        )

    def has_any(needles: list[str]) -> bool:
        return any(n in t for n in needles)

    # Heurísticas simples pero útiles para decidir el set de validaciones.
    if has_any(["receta", "receta médica", "prescripcion", "prescripción", "r/", "vía", "mg", "ml", "comprim", "caps"]):
        return DocumentClassificationResult(
            success=True,
            document_type="prescription",
            confidence=0.85,
        )
    if has_any(["orden", "indicación", "solicito", "solicitud", "laboratorio", "análisis", "examen", "estudio", "radiolog"]):
        return DocumentClassificationResult(
            success=True,
            document_type="medical_order",
            confidence=0.8,
        )
    if has_any(["constancia", "certifica", "certificado", "se hace constar", "por la presente"]):
        return DocumentClassificationResult(
            success=True,
            document_type="certificate",
            confidence=0.78,
        )

    return DocumentClassificationResult(
        success=True,
        document_type="medical_document",
        confidence=0.4,
        warnings=["No se detectaron palabras clave claras para una categoría específica."],
    )

