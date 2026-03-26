from __future__ import annotations

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.models import MedicalNoteOrganizerResponse
from app.workflow import organize_medical_note


app = FastAPI(title="Medical Note Organizer AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.post("/api/organize", response_model=MedicalNoteOrganizerResponse)
async def organize(file: UploadFile = File(...)) -> MedicalNoteOrganizerResponse:
    """
    Recibe un archivo (PDF o imagen), ejecuta el workflow agentic y devuelve JSON estructurado.
    """
    return await organize_medical_note(file)

