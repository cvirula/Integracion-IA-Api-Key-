from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from openai import OpenAI

from app.core.config import settings
from pydantic import Field

from app.models import LlmExtractionResult, ToolResult
from app.utils.date_utils import parse_date_to_iso


def _strip_code_fences(s: str) -> str:
    s = (s or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z0-9]*\n", "", s)
        s = s.rstrip("`").strip()
    return s


def _extract_first_json_object(s: str) -> Optional[str]:
    s = _strip_code_fences(s)
    # Toma el primer bloque {...} (no perfecto, pero suficiente para obtener el JSON principal).
    match = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if not match:
        return None
    return match.group(0)


def _heuristic_extract(text: str, document_type: str) -> LlmExtractionResult:
    warnings: List[str] = []
    extracted_data: Dict[str, Any] = {}

    # Fecha (primer match)
    iso_date = None
    for m in re.finditer(r"(\d{1,2}[\/\-.]\d{1,2}[\/\-.]\d{2,4}|\d{4}[\/\-.]\d{1,2}[\/\-.]\d{1,2})", text):
        iso_date = parse_date_to_iso(m.group(1))
        if iso_date:
            break

    # Nombre de paciente/doctor (heurístico por etiquetas)
    patient = None
    m_patient = re.search(r"paciente[:\s]*([A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s]{3,80})", text, flags=re.IGNORECASE)
    if m_patient:
        patient = " ".join(m_patient.group(1).split()).strip()

    doctor = None
    m_doc = re.search(r"(doctor|m[eé]dico)[:\s]*([A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s]{3,80})", text, flags=re.IGNORECASE)
    if m_doc:
        doctor = " ".join(m_doc.group(2).split()).strip()

    # Medicamentos: una aproximación para generar estructura mínima
    medications: List[Dict[str, Any]] = []
    med_pattern = re.compile(
        r"(?P<name>[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ\s\-]{2,40})\s*(?P<dose>\d+(?:\.\d+)?)\s*(?P<unit>mg|ml|mcg)\b",
        flags=re.IGNORECASE,
    )
    for m in med_pattern.finditer(text):
        name = " ".join(m.group("name").split()).strip()
        dosage = f"{m.group('dose')}{m.group('unit').lower()}"
        medications.append({"name": name, "dosage": dosage, "frequency": None})

    extracted_data["patient_name"] = patient
    extracted_data["doctor_name"] = doctor
    extracted_data["medications"] = medications
    extracted_data["dates"] = {"issue_date": iso_date, "start_date": None, "end_date": None}

    # Resumen
    preview = " ".join(text.split())[:300]
    summary = f"Documento tipo '{document_type}'. Texto interpretado (resumen heurístico): {preview}..."

    if settings.openai_api_key is None:
        warnings.append("OPENAI_API_KEY no configurada: se usaron heurísticas (puede requerir revisión).")
    if not extracted_data.get("medications"):
        warnings.append("No se detectaron medicamentos de forma confiable en el texto (heurístico).")

    return LlmExtractionResult(summary=summary, extracted_data=extracted_data, warnings=warnings)


def _build_prompt(text: str, document_type: str) -> str:
    # IMPORTANTE: pedimos JSON *exacto* (sin texto extra).
    return f"""
Eres un asistente que interpreta documentos médicos no clínicos (recetas/órdenes/constancias).
Tu tarea es extraer información estructurada y un resumen claro.

INSTRUCCIONES:
1) No inventes datos. Si falta algo, usa null.
2) Responde SOLO con JSON válido.
3) El JSON debe tener exactamente estas claves: summary, extracted_data, warnings.

Esquema de extracted_data (orientativo; debes llenar lo que exista):
{{
  "patient_name": string | null,
  "doctor_name": string | null,
  "medications": [
    {{
      "name": string | null,
      "dosage": string | null,
      "frequency": string | null
    }}
  ],
  "dates": {{
    "issue_date": string (YYYY-MM-DD) | null,
    "start_date": string (YYYY-MM-DD) | null,
    "end_date": string (YYYY-MM-DD) | null
  }}
}}

document_type sugerido: {document_type}

TEXTO DEL DOCUMENTO:
\"\"\"{text}\"\"\"
""".strip()


async def llm_extract_and_summarize(text: str, document_type: str) -> ToolResult:
    """
    Herramienta de LLM: extracción estructurada + resumen, en JSON.
    """
    prompt = _build_prompt(text, document_type)

    class LlmExtractionToolResult(ToolResult):
        summary: str = ""
        extracted_data: Dict[str, Any] = Field(default_factory=dict)

    # Si no hay API key, usamos heurística para mantener el sistema ejecutable.
    if not settings.openai_api_key:
        result = _heuristic_extract(text, document_type)
        return LlmExtractionToolResult(
            success=True,
            error=None,
            warnings=result.warnings,
            summary=result.summary,
            extracted_data=result.extracted_data,
        )

    try:
        client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )

        completion = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "Responde siempre con JSON válido y no incluyas explicaciones."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

        raw = completion.choices[0].message.content or ""
        json_str = _extract_first_json_object(raw)
        if not json_str:
            return LlmExtractionToolResult(
                success=False,
                error="No se pudo obtener JSON desde la respuesta del LLM.",
                warnings=[],
            )

        parsed = json.loads(json_str)
        summary = parsed.get("summary") or ""
        extracted_data = parsed.get("extracted_data") or {}
        warnings = parsed.get("warnings") or []

        # Validación mínima: ensure dict
        if not isinstance(extracted_data, dict):
            return LlmExtractionToolResult(
                success=False,
                error="LLM devolvió extracted_data que no es un objeto.",
                warnings=[],
            )

        return LlmExtractionToolResult(
            success=True,
            error=None,
            warnings=warnings,
            summary=summary,
            extracted_data=extracted_data,
        )

    except Exception as e:
        # Si la cuota está agotada o el proveedor rechaza la petición,
        # no bloqueamos el sistema: hacemos fallback a heurísticas.
        # Así el workflow puede devolver `success` o `needs_review` en vez de `error`.
        heuristic = _heuristic_extract(text, document_type)
        fallback_warnings = [
            "Fallo al llamar LLM (posible cuota/límite del API): usando extracción heurística como fallback.",
            f"Detalle: {e}",
        ]
        return LlmExtractionToolResult(
            success=True,
            error=None,
            warnings=(heuristic.warnings or []) + fallback_warnings,
            summary=heuristic.summary,
            extracted_data=heuristic.extracted_data,
        )

