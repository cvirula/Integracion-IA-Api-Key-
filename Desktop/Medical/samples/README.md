# Samples de prueba

Incluye casos diseñados para disparar los 3 estados del workflow:

- `success.pdf`: extracción y validación consistentes.
- `ambiguous.pdf`: datos incompletos/ambiguos (por ejemplo, falta dosis o fecha).
- `error_corrupted.pdf`: archivo inválido para el parser PDF (fuerza estado `error`).

## Cómo generarlos

Desde la carpeta raíz del proyecto:

```bash
pip install -r samples/requirements.txt
python samples/generate_samples.py
```

Si ya existen los PDFs, el script los sobreescribe.

