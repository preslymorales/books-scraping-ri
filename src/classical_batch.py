"""Extrae el catálogo clásico desde un manifiesto y HTML locales."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path

from .classical_scraper import extraer_libro

COLUMNAS = [
    "doc_id", "book_id", "title", "category", "description", "price",
    "currency", "rating", "available_stock", "number_of_reviews",
    "image_url", "source_url", "scraped_at",
]


def procesar_manifiesto(manifiesto, carpeta_html, carpeta_salida):
    with Path(manifiesto).open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    if len({fila["doc_id"] for fila in filas}) != len(filas):
        raise ValueError("El manifiesto contiene doc_id duplicados")

    resultados, errores = [], []
    for fila in filas:
        doc_id, url = fila["doc_id"], fila["source_url"]
        try:
            html = (Path(carpeta_html) / f"{doc_id}.html").read_bytes()
            datos, fallos = extraer_libro(html, doc_id, url)
        except OSError as error:
            datos = dict.fromkeys(COLUMNAS)
            datos.update(doc_id=doc_id, source_url=url,
                         scraped_at=datetime.now(timezone.utc).isoformat())
            fallos = [{"doc_id": doc_id, "campo": "html", "error": str(error)}]
        resultados.append(datos)
        errores.extend(fallos)

    salida = Path(carpeta_salida)
    salida.mkdir(parents=True, exist_ok=True)
    for nombre, columnas, registros in [
        ("books_classical.csv", COLUMNAS, resultados),
        ("classical_errors.csv", ["doc_id", "campo", "error"], errores),
    ]:
        with (salida / nombre).open("w", encoding="utf-8", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=columnas)
            escritor.writeheader()
            escritor.writerows(registros)
    return len(resultados), len(errores)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default="data/processed/urls.csv")
    parser.add_argument("--html-dir", default="data/raw/books")
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()
    total, errores = procesar_manifiesto(args.manifest, args.html_dir, args.output_dir)
    print(f"Libros procesados: {total}")
    print(f"Errores de campo: {errores}")
    return 1 if errores else 0


if __name__ == "__main__":
    raise SystemExit(main())
