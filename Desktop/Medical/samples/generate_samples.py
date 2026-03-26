from __future__ import annotations

from pathlib import Path


def write_pdf(path: Path, lines: list[str]) -> None:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter

    x = 50
    y = height - 50
    line_height = 14

    for line in lines:
        c.drawString(x, y, line)
        y -= line_height
        if y < 50:
            c.showPage()
            y = height - 50

    c.save()


def main() -> None:
    out_dir = Path(__file__).resolve().parent

    # Caso: success
    write_pdf(
        out_dir / "success.pdf",
        [
            "RECETA MEDICA",
            "Paciente: Juan Perez",
            "Doctor: Dra. Maria Gomez",
            "Fecha de emision: 2026-03-01",
            "",
            "Indicaciones:",
            "Paracetamol 500 mg cada 8 horas por 5 dias",
        ],
    )

    # Caso: needs_review (ambigüedad: falta dosis o fecha)
    write_pdf(
        out_dir / "ambiguous.pdf",
        [
            "RECETA MEDICA",
            "Paciente: Ana Rodriguez",
            "Doctor: Dr. Luis Herrera",
            "",
            "Indicaciones:",
            "Amoxicilina mg cada 8 horas",  # dosis incompleta
            "Por favor confirmar dosis exacta y fecha de emisión.",
        ],
    )

    # Caso: error (archivo no corresponde a un PDF válido)
    (out_dir / "error_corrupted.pdf").write_bytes(b"this is not a valid PDF")

    print("Samples generados en:", out_dir)


if __name__ == "__main__":
    main()

