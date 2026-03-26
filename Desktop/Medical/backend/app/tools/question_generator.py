from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from openai import OpenAI

from app.core.config import settings
from app.models import ToolResult


class QuestionGenerationResult(ToolResult):
    clarifying_questions: List[str] = []


def _heuristic_questions(issues: List[str], document_type: str, extracted_data: Dict[str, Any]) -> List[str]:
    questions: List[str] = []

    # Priorizamos preguntas específicas basadas en patrones de las issues.
    for issue in issues:
        i = issue.lower()
        if "paciente" in i:
            questions.append("¿Cuál es el nombre completo del paciente tal como aparece en el documento?")
        elif "medicamentos" in i or "medicamento" in i:
            questions.append("¿Qué medicamentos y cantidades exactas están indicados en la receta u orden?")
        elif "dosis" in i:
            # Extra: intentamos mencionar el nombre si existe.
            meds = extracted_data.get("medications") or []
            med_name = None
            for m in meds:
                if m and isinstance(m, dict) and m.get("dosage") in (None, "", "null"):
                    med_name = m.get("name")
                    break
            if med_name:
                questions.append(f"¿Cuál es la dosis exacta para '{med_name}'?")
            else:
                questions.append("¿Cuál es la dosis exacta para el/los medicamentos indicados?")
        elif "issue_date" in i or "fecha" in i:
            questions.append("¿Cuál es la fecha de emisión (issue_date) que figura en el documento?")
        else:
            questions.append(f"¿Podrías confirmar el siguiente punto ambiguo: {issue}")

    # Aseguramos al menos 2 preguntas si needs_clarification = true.
    while len(questions) < 2:
        questions.append("¿Puedes proporcionar detalles adicionales que falten para completar la extracción con precisión?")

    # Quitamos duplicados por texto.
    deduped: List[str] = []
    seen = set()
    for q in questions:
        qn = q.strip()
        if qn and qn not in seen:
            seen.add(qn)
            deduped.append(qn)
    return deduped[:6]


async def generate_clarifying_questions(
    *,
    extracted_data: Dict[str, Any],
    issues: List[str],
    document_type: str,
) -> QuestionGenerationResult:
    """
    Tool 4: generación de preguntas de aclaración.
    Usa LLM si hay API key; si no, usa heurísticas.
    """
    if not issues:
        # Si no hay issues pero el workflow llega aquí, igual pedimos dos aclaraciones genéricas.
        return QuestionGenerationResult(
            success=True,
            clarifying_questions=_heuristic_questions(["Información incompleta detectada."], document_type, extracted_data),
            warnings=["El validador no aportó issues explícitas; se generaron preguntas genéricas."],
        )

    if not settings.openai_api_key:
        return QuestionGenerationResult(
            success=True,
            clarifying_questions=_heuristic_questions(issues, document_type, extracted_data),
            warnings=["OPENAI_API_KEY no configurada: se usaron heurísticas para las preguntas."],
        )

    prompt = f"""
Eres un asistente que genera preguntas de aclaración para completar extracción de documentos médicos no clínicos.
NO inventes datos; las preguntas deben basarse en estas issues:
{json.dumps(issues, ensure_ascii=False)}

document_type: {document_type}

Responde SOLO con JSON válido con una clave:
{{
  "clarifying_questions": ["string", "string"]
}}
"""
    try:
        client = OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)
        completion = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "Responde con JSON válido y sin texto extra."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        raw = completion.choices[0].message.content or ""
        match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
        if not match:
            return QuestionGenerationResult(
                success=True,
                clarifying_questions=_heuristic_questions(issues, document_type, extracted_data),
                warnings=["El LLM no devolvió JSON identificable; se usaron heurísticas."],
            )
        parsed = json.loads(match.group(0))
        questions = parsed.get("clarifying_questions") or []
        if not isinstance(questions, list) or len(questions) < 2:
            questions = _heuristic_questions(issues, document_type, extracted_data)
        return QuestionGenerationResult(success=True, clarifying_questions=[str(q) for q in questions[:6]])
    except Exception as e:
        return QuestionGenerationResult(
            success=True,
            clarifying_questions=_heuristic_questions(issues, document_type, extracted_data),
            warnings=[f"Fallo al llamar LLM para preguntas: {e}. Se usaron heurísticas."],
        )

