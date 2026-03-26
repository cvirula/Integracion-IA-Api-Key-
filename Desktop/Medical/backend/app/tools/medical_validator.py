from __future__ import annotations

import re
from typing import Any, Dict, List

from app.models import ExtractedMedicalData, ToolResult
from app.utils.date_utils import compare_iso_dates, parse_date_to_iso


class MedicalValidationResult(ToolResult):
    needs_clarification: bool = False
    issues: List[str] = []
    validated_data: Dict[str, Any] = {}


def _is_iso_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", value.strip()))


def validate_medical_data(extracted_data: Dict[str, Any], document_type: str) -> MedicalValidationResult:
    """
    Tool 3: validación de datos médicos (fechas, dosis, coherencia).
    No inventa datos; marca ambigüedad si falta información.
    """
    issues: List[str] = []
    warnings: List[str] = []

    try:
        parsed = ExtractedMedicalData.model_validate(extracted_data or {})
    except Exception as e:
        return MedicalValidationResult(success=False, error=f"No se pudo validar extracted_data: {e}")

    validated = parsed.model_dump()

    patient_name = parsed.patient_name
    medications = parsed.medications or []
    dates = parsed.dates

    # Reglas según tipo (conservadoras para evitar inventar).
    require_patient = document_type in {"prescription", "medical_order"}
    require_meds = document_type in {"prescription", "medical_order"}
    require_dosage = document_type == "prescription"
    require_issue_date = document_type in {"prescription", "medical_order"}

    if require_patient and (not patient_name or not str(patient_name).strip()):
        issues.append("Falta el nombre del paciente.")
        warnings.append("Nombre del paciente no identificado con suficiente certeza.")

    if require_meds and (not medications):
        issues.append("No se detectaron medicamentos en el documento.")
        warnings.append("El documento no contiene una lista de medicamentos clara.")

    if medications:
        for idx, med in enumerate(medications):
            if not med.name or not str(med.name).strip():
                issues.append(f"Medicamento #{idx+1} sin nombre.")
                warnings.append("Existe un medicamento sin nombre legible.")
            if require_dosage and (not med.dosage or not str(med.dosage).strip()):
                issues.append(f"Falta la dosis para el medicamento '{med.name or 'sin nombre'}'.")
                warnings.append("Dosis incompleta/ausente.")

    # Fechas: aceptamos iso o valores parseables a iso (sin modificar el original).
    def check_date(field: str, value: Any) -> None:
        if not value or not isinstance(value, str) or not value.strip():
            return
        if _is_iso_date(value):
            return
        iso = parse_date_to_iso(value)
        if iso is None:
            issues.append(f"Formato de fecha inválido para '{field}'.")
            warnings.append(f"Fecha '{field}' no cumple formato esperado.")

    if require_issue_date and (not dates.issue_date or not str(dates.issue_date).strip()):
        issues.append("Falta la fecha de emisión (issue_date).")
        warnings.append("No se identificó la fecha del documento.")

    check_date("issue_date", dates.issue_date)
    check_date("start_date", dates.start_date)
    check_date("end_date", dates.end_date)

    # Coherencia start/end
    if dates.start_date and dates.end_date and _is_iso_date(dates.start_date) and _is_iso_date(dates.end_date):
        try:
            if not compare_iso_dates(dates.start_date, dates.end_date):
                issues.append("La fecha de fin (end_date) es anterior a la fecha de inicio (start_date).")
                warnings.append("Inconsistencia de rango de fechas.")
        except Exception:
            # Si no se puede comparar, no forzamos error: pedimos revisión.
            issues.append("No se pudo validar coherencia entre start_date y end_date.")

    needs_clarification = len(issues) > 0

    return MedicalValidationResult(
        success=True,
        warnings=warnings,
        needs_clarification=needs_clarification,
        issues=issues,
        validated_data=validated,
    )

