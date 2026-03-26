from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


StatusType = Literal["success", "needs_review", "error"]


class ToolTraceItem(BaseModel):
    tool: str
    reason: str
    success: bool


class MedicalNoteOrganizerResponse(BaseModel):
    status: StatusType
    document_type: str
    summary: str
    extracted_data: Dict[str, Any] = Field(default_factory=dict)
    warnings: List[str] = Field(default_factory=list)
    needs_clarification: bool
    clarifying_questions: List[str] = Field(default_factory=list)
    tool_trace: List[ToolTraceItem]


class MedicationEntry(BaseModel):
    name: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None


class MedicalDates(BaseModel):
    issue_date: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class ExtractedMedicalData(BaseModel):
    """
    Modelo tolerante: el LLM puede devolver campos extra. Para validación
    solo usamos lo que nos interesa y dejamos lo demás en `extra`.
    """

    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None
    medications: List[MedicationEntry] = Field(default_factory=list)
    dates: MedicalDates = Field(default_factory=MedicalDates)

    model_config = ConfigDict(extra="allow")


class LlmExtractionResult(BaseModel):
    summary: str
    extracted_data: Dict[str, Any]
    warnings: List[str] = Field(default_factory=list)


class ToolResult(BaseModel):
    success: bool
    warnings: List[str] = Field(default_factory=list)
    error: Optional[str] = None

