import csv
import random
from pathlib import Path
from collections import Counter

# Raíz del proyecto  src/ -> raíz del repo.
ROOT = Path(__file__).resolve().parents[1]

# Rutas de entrada (log del crawler) y salida (archivos para anotación manual).
CRAWL_LOG = ROOT / "data/processed/crawl_log.csv"
OUTPUT = ROOT / "data/gold_standard"

# Semilla fija para que el muestreo sea reproducible entre ejecuciones y compañeros.
SEED = 42
# Cantidad total de documentos a muestrear para el gold standard.
SAMPLE_SIZE = 50

# Columnas esperadas en las plantillas de anotación manual de cada libro.
FIELDS = [
    "doc_id",
    "book_id",
    "title",
    "category",
    "description",
    "price",
    "currency",
    "rating",
    "available_stock",
    "number_of_reviews",
    "image_url"
]


def write_csv(path, rows, fields):
    """Escribe una lista de diccionarios en un CSV con cabecera UTF-8."""
    # newline="" evita líneas en blanco extra en Windows al usar csv.DictWriter.
    with path.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=fields
        )
        writer.writeheader()
        writer.writerows(rows)


def generate_sample():
    """Selecciona una muestra reproducible de documentos y genera plantillas A/B."""
    # utf-8-sig limpia el BOM si el CSV fue guardado o exportado desde Excel/Windows.
    with CRAWL_LOG.open(
        encoding="utf-8-sig", newline=""
    ) as file:
        documents = list(csv.DictReader(file))

    # Ordenar antes de muestrear garantiza el mismo orden base antes de aplicar SEED.
    documents.sort(key=lambda row: row["doc_id"])

    # Validar unicidad de identificadores para evitar colisiones en el gold standard.
    ids = [row["doc_id"] for row in documents]

    duplicates = {
        doc_id: count
        for doc_id, count in Counter(ids).items()
        if count > 1
    }

    print("Total de registros:", len(ids))
    print("Documentos únicos:", len(set(ids)))
    print("Documentos duplicados:", len(duplicates))

    for doc_id, count in duplicates.items():
        print(f"{doc_id}: {count} registros")
    # Verificar que haya suficientes registros para cubrir el tamaño de muestra.
    if len(documents) < SAMPLE_SIZE:
        raise ValueError("No existen suficientes documentos")

    # Eliminar registros duplicados de la muestra.
    unique_documents = {}

    for document in documents:

        doc_id = document["doc_id"].strip()

        if not doc_id:
            continue

        html_path = document["html_path"].strip()

        if not html_path:
            continue

        # Verificar que el HTML exista.
        if not (ROOT / html_path).is_file():
            continue

        unique_documents[doc_id] = document

    print("Registros originales:", len(documents))
    print("Documentos únicos válidos:", len(unique_documents))

    documents = sorted(
        unique_documents.values(),
        key=lambda row: row["doc_id"]
    )

    if len(documents) < SAMPLE_SIZE:
        raise ValueError(
            "No existen 50 documentos únicos válidos"
        )


    # Generador aislado (no toca random global) para muestreo determinista.
    rng = random.Random(SEED)
    selected = rng.sample(documents, SAMPLE_SIZE)
    
    assert len(selected) == 50
    assert len({row["doc_id"] for row in selected}) == 50

    print("Muestra verificada: 50 documentos únicos")
    # Reordenar la muestra final por doc_id para facilitar revisión y diffs en Git.
    selected.sort(key=lambda row: row["doc_id"])

    # Crear carpeta de salida si aún no existe.
    OUTPUT.mkdir(parents=True, exist_ok=True)

    sample = []
    annotation_a = []
    annotation_b = []

    # Repartir los 50 documentos en dos mitades iguales (25 para A, 25 para B).
    for index, document in enumerate(selected):
        person = "A" if index < 25 else "B"

        # Índice general de la muestra con trazabilidad al HTML original.
        sample.append({
            "doc_id": document["doc_id"],
            "source_url": document["source_url"],
            "html_path": document["html_path"],
            "annotator": person
        })

        # Plantilla vacía con doc_id precargado para que cada anotador rellene FIELDS.
        annotation = dict.fromkeys(FIELDS, "")
        annotation["doc_id"] = document["doc_id"]

        if person == "A":
            annotation_a.append(annotation)
        else:
            annotation_b.append(annotation)

    # Guardar índice maestro y hojas separadas por anotador.
    write_csv(
        OUTPUT / "sample_50.csv",
        sample,
        ["doc_id", "source_url", "html_path", "annotator"]
    )
    write_csv(
        OUTPUT / "annotation_A.csv",
        annotation_a,
        FIELDS
    )
    write_csv(
        OUTPUT / "annotation_B.csv",
        annotation_b,
        FIELDS
    )

    # Resumen rápido en consola para verificar el reparto.
    print("Semilla:", SEED)
    print("Documentos seleccionados:", len(sample))
    print("Persona A:", len(annotation_a))
    print("Persona B:", len(annotation_b))


if __name__ == "__main__":
    generate_sample()