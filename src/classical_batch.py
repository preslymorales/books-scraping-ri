"""Extracción clásica desde HTML locales verificados."""

import argparse
import csv
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from .classical_scraper import extraer_libro


COLUMNAS = [
    "doc_id", "book_id", "title", "category", "description",
    "price", "currency", "rating", "available_stock",
    "number_of_reviews", "image_url", "source_url", "scraped_at"
]


def leer_csv(ruta):
    with Path(ruta).open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def guardar_csv(ruta, columnas, filas):
    with Path(ruta).open(
        "w", encoding="utf-8", newline=""
    ) as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)


def procesar_manifiesto(
    manifiesto, carpeta_html, carpeta_salida,
    crawl_log="data/processed/crawl_log.csv"
):
    filas = leer_csv(manifiesto)

    if len({f["doc_id"] for f in filas}) != len(filas):
        raise ValueError("El manifiesto contiene doc_id duplicados")

    adquisiciones = {
        (r["doc_id"], r["source_url"]): r
        for r in leer_csv(crawl_log)
        if r["status"] in {"ok", "reutilizado"}
    }

    resultados = []
    errores = []

    for fila in filas:
        doc_id = fila["doc_id"]
        url = fila["source_url"]

        try:
            registro = adquisiciones.get((doc_id, url))

            if registro is None:
                raise ValueError("Ficha sin adquisición válida en el log")

            html = (
                Path(carpeta_html) / f"{doc_id}.html"
            ).read_bytes()

            if sha256(html).hexdigest() != registro["sha256"]:
                raise ValueError("SHA-256 diferente al registrado")

            datos, fallos = extraer_libro(html, doc_id, url)

        except (OSError, ValueError) as error:
            datos = dict.fromkeys(COLUMNAS)
            datos.update(
                doc_id=doc_id,
                source_url=url,
                scraped_at=datetime.now(timezone.utc).isoformat()
            )
            fallos = [{
                "doc_id": doc_id,
                "campo": "html",
                "error": str(error)
            }]

        resultados.append(datos)
        errores.extend(fallos)

    conteo = Counter(
        r["book_id"] for r in resultados if r["book_id"]
    )

    duplicados = [
        {
            "book_id": r["book_id"],
            "doc_id": r["doc_id"],
            "source_url": r["source_url"],
            "occurrences": conteo[r["book_id"]]
        }
        for r in resultados
        if r["book_id"] and conteo[r["book_id"]] > 1
    ]

    for duplicado in duplicados:
        errores.append({
            "doc_id": duplicado["doc_id"],
            "campo": "book_id",
            "error": "UPC duplicado"
        })
    salida = Path(carpeta_salida)
    salida.mkdir(parents=True, exist_ok=True)

    guardar_csv(
        salida / "books_classical.csv", COLUMNAS, resultados
    )
    guardar_csv(
        salida / "classical_errors.csv",
        ["doc_id", "campo", "error"], errores
    )
    guardar_csv(
        salida / "duplicate_upcs.csv",
        ["book_id", "doc_id", "source_url", "occurrences"],
        duplicados
    )

    print("Documentos con UPC duplicado:", len(duplicados))

    return len(resultados), len(errores)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="data/processed/urls.csv")
    parser.add_argument("--html-dir", default="data/raw/books")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument(
        "--crawl-log", default="data/processed/crawl_log.csv"
    )
    args = parser.parse_args()

    total, errores = procesar_manifiesto(
        args.manifest, args.html_dir,
        args.output_dir, args.crawl_log
    )

    print("Libros procesados:", total)
    print("Errores de campo:", errores)

    return 1 if errores else 0


if __name__ == "__main__":
    raise SystemExit(main())