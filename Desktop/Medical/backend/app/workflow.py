from __future__ import annotations

from typing import Any, Dict, List

from fastapi import UploadFile

from app.models import MedicalNoteOrganizerResponse, ToolTraceItem
from app.core.config import settings
from app.tools.document_classifier import classify_document
from app.tools.llm_extraction import llm_extract_and_summarize
from app.tools.medical_validator import validate_medical_data
from app.tools.question_generator import generate_clarifying_questions
from app.tools.text_extractor import extractor_extract_text


def _trace_item(tool: str, reason: str, success: bool) -> ToolTraceItem:
    return ToolTraceItem(tool=tool, reason=reason, success=success)


async def organize_medical_note(file: UploadFile) -> MedicalNoteOrganizerResponse:
    tool_trace: List[ToolTraceItem] = []
    warnings: List[str] = []

    filename = file.filename or "uploaded_file"
    content_type = file.content_type

    try:
        file_bytes = await file.read()
    except Exception as e:
        return MedicalNoteOrganizerResponse(
            status="error",
            document_type="medical_document",
            summary="",
            extracted_data={},
            warnings=[f"No se pudo leer el archivo: {e}"],
            needs_clarification=False,
            clarifying_questions=[],
            tool_trace=[_trace_item("file_reader", "Error al leer el archivo.", False)],
        )

    if len(file_bytes) > settings.max_upload_bytes:
        return MedicalNoteOrganizerResponse(
            status="error",
            document_type="medical_document",
            summary="",
            extracted_data={},
            warnings=[f"El archivo excede el máximo permitido ({settings.max_upload_bytes} bytes)."],
            needs_clarification=False,
            clarifying_questions=[],
            tool_trace=[_trace_item("file_size_check", "El archivo es demasiado grande.", False)],
        )

    # Tool 1: extractor de texto
    text_result = await extractor_extract_text(file_bytes=file_bytes, filename=filename, content_type=content_type)
    tool_trace.append(
        _trace_item(
            "extractor_extract_text",
            text_result.error or ("Extracción OK" if text_result.success else "Fallo en extracción."),
            text_result.success,
        )
    )

    if not text_result.success:
        return MedicalNoteOrganizerResponse(
            status="error",
            document_type="medical_document",
            summary="",
            extracted_data={},
            warnings=text_result.warnings + ([text_result.error] if text_result.error else []),
            needs_clarification=False,
            clarifying_questions=[],
            tool_trace=tool_trace,
        )

    text = text_result.text

    # Tool 2: clasificación
    classification = classify_document(text, filename=filename)
    tool_trace.append(
        _trace_item(
            "classify_document",
            classification.error or f"Se asignó document_type='{classification.document_type}'.",
            classification.success,
        )
    )
    if not classification.success:
        return MedicalNoteOrganizerResponse(
            status="error",
            document_type="medical_document",
            summary="",
            extracted_data={},
            warnings=classification.warnings + ([classification.error] if classification.error else []),
            needs_clarification=False,
            clarifying_questions=[],
            tool_trace=tool_trace,
        )

    document_type = classification.document_type

    # LLM: extracción estructurada + resumen
    llm_result = await llm_extract_and_summarize(text, document_type)
    tool_trace.append(
        _trace_item(
            "llm_extract_and_summarize",
            llm_result.error or "Extracción/Resúmen generado por el modelo (o heurística si falta API key).",
            llm_result.success,
        )
    )

    if not llm_result.success:
        return MedicalNoteOrganizerResponse(
            status="error",
            document_type=document_type,
            summary="",
            extracted_data={},
            warnings=llm_result.warnings + ([llm_result.error] if llm_result.error else []),
            needs_clarification=False,
            clarifying_questions=[],
            tool_trace=tool_trace,
        )

    extracted_data: Dict[str, Any] = getattr(llm_result, "extracted_data", {}) or {}
    summary: str = getattr(llm_result, "summary", "") or ""
    warnings.extend(llm_result.warnings or [])

    # Tool 3: validación
    validation = validate_medical_data(extracted_data, document_type)
    tool_trace.append(
        _trace_item(
            "validate_medical_data",
            validation.error
            or ("Datos consistentes." if validation.success and not validation.needs_clarification else "Se requieren aclaraciones."),
            validation.success,
        )
    )

    if not validation.success:
        return MedicalNoteOrganizerResponse(
            status="error",
            document_type=document_type,
            summary=summary,
            extracted_data=extracted_data,
            warnings=validation.warnings + ([validation.error] if validation.error else []),
            needs_clarification=False,
            clarifying_questions=[],
            tool_trace=tool_trace,
        )

    warnings.extend(validation.warnings or [])
    needs_clarification = bool(validation.needs_clarification)

    if needs_clarification:
        # Tool 4: preguntas
        q_result = await generate_clarifying_questions(
            extracted_data=extracted_data,
            issues=validation.issues or [],
            document_type=document_type,
        )
        tool_trace.append(
            _trace_item(
                "generate_clarifying_questions",
                q_result.error or "Preguntas de aclaración generadas.",
                q_result.success,
            )
        )
        clarifying_questions = q_result.clarifying_questions or []
        warnings.extend(q_result.warnings or [])

        # Regla: si needs_clarification=true deben existir al menos 2 preguntas.
        if len(clarifying_questions) < 2:
            # Aseguramos mínimo 2.
            clarifying_questions = (clarifying_questions + ["¿Puedes confirmar el/los datos faltantes?"])[:2]

        return MedicalNoteOrganizerResponse(
            status="needs_review",
            document_type=document_type,
            summary=summary,
            extracted_data=extracted_data,
            warnings=warnings,
            needs_clarification=True,
            clarifying_questions=clarifying_questions,
            tool_trace=tool_trace,
        )

    return MedicalNoteOrganizerResponse(
        status="success",
        document_type=document_type,
        summary=summary,
        extracted_data=extracted_data,
        warnings=warnings,
        needs_clarification=False,
        clarifying_questions=[],
        tool_trace=tool_trace,
    )

