# Medical Note Organizer AI

Sistema web para subir documentos médicos no clínicos (recetas/órdenes/constancias simples) y devolver una salida estructurada, validada y explicable usando un flujo agentic.

## Estructura del proyecto

- `backend/`: API REST con **FastAPI** + **Pydantic**.
- `frontend/`: UI con **Next.js** para subir el archivo y mostrar resultados.
- `samples/`: generador de archivos de prueba (PDF) para casos `success`, `needs_review` y `error`.

## Arquitectura (alto nivel)

1. **Frontend**: sube un archivo (PDF o imagen) a `POST /api/organize`.
2. **Backend (workflow agentic)**:
   - Tool 1: extracción de texto (PDF parser / OCR opcional)
   - Tool 2: clasificación del documento (heurística basada en keywords)
   - Tool 3: LLM para extracción estructurada + resumen (JSON válido)
   - Tool 4: validación médica (fechas, dosis, coherencia)
   - Tool 5: generación de preguntas de aclaración si falta información (heurística o LLM)
3. **Decision engine**:
   - `success`: todo consistente
   - `needs_review`: hay ambigüedad/datos faltantes
   - `error`: falla el procesamiento (por ejemplo, extractor o LLM)

## Tools utilizadas (implementadas como funciones separadas)

- `extractor_extract_text` (`backend/app/tools/text_extractor.py`)
- `classify_document` (`backend/app/tools/document_classifier.py`)
- `validate_medical_data` (`backend/app/tools/medical_validator.py`)
- `generate_clarifying_questions` (`backend/app/tools/question_generator.py`)
- `llm_extract_and_summarize` (`backend/app/tools/llm_extraction.py`) para extracción + resumen en JSON

Además, el workflow registra `tool_trace` con TODAS las tools ejecutadas.

## Requisitos

- Python 3.10+ (recomendado)
- Node.js 18+ (recomendado)
- (Opcional para OCR en imágenes) Tesseract OCR instalado en el sistema
- (Para que el LLM sea real) variable de entorno `OPENAI_API_KEY`

## Backend: cómo ejecutar

1. Instala dependencias:
   ```bash
   pip install -r backend/requirements.txt
   ```
2. Configura variables de entorno (modo LLM real):
   - Abre `backend/.env` y pega tu `OPENAI_API_KEY`.
   - También puedes ajustar (opcional):
     - `OPENAI_BASE_URL`
     - `OPENAI_MODEL`
3. Ejecuta el servidor:
   ```bash
   cd backend
   uvicorn app.main:app --reload --port 8000
   ```
4. URL de salud:
   - `GET http://localhost:8000/health`

## Frontend: cómo ejecutar

1. Instala dependencias:
   ```bash
   cd frontend
   npm install
   ```
2. Ejecuta en modo dev:
   ```bash
   npm run dev
   ```
3. Ajusta si necesitas backend remoto:
   - `frontend/.env.local`:
     - `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`

## Flujo agentic (decisiones)

La API devuelve exactamente este esquema:

```json
{
  "status": "success|needs_review|error",
  "document_type": "medical_document",
  "summary": "string",
  "extracted_data": {},
  "warnings": [],
  "needs_clarification": false,
  "clarifying_questions": [],
  "tool_trace": [
    { "tool": "string", "reason": "string", "success": true }
  ]
}
```

Reglas:

- Si `needs_clarification=true` entonces `clarifying_questions` tiene al menos 2 preguntas.
- Si `needs_clarification=false`, `clarifying_questions=[]`.
- `tool_trace` registra TODAS las tools utilizadas en el orden de ejecución.
- No se inventan datos: si falta algo, se marca `needs_review` y se pregunta.

## Ejemplos de uso (casos)

### Generar samples

```bash
pip install -r samples/requirements.txt
python samples/generate_samples.py
```

Luego tendrás:

- `samples/success.pdf`
- `samples/ambiguous.pdf`
- `samples/error_corrupted.pdf`

### Request con cURL

Ejemplo `success`:

```bash
curl -X POST "http://localhost:8000/api/organize" -F "file=@samples/success.pdf"
```

Ejemplo `needs_review` (ambigüedad):

```bash
curl -X POST "http://localhost:8000/api/organize" -F "file=@samples/ambiguous.pdf"
```

Ejemplo `error` (archivo inválido):

```bash
curl -X POST "http://localhost:8000/api/organize" -F "file=@samples/error_corrupted.pdf"
```

## Nota importante sobre el LLM

- Si `OPENAI_API_KEY` NO está configurada, el sistema sigue corriendo usando extracción heurística.
- En ese caso, es más probable que el validador marque `needs_review`.

