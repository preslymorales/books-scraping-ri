import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "data/gold_standard"




def read_csv(filename, delimiter=";"):
    with (DIRECTORY / filename).open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(
            file,
            delimiter=delimiter,
            quotechar='"',
            doublequote=True,
            strict=True
        )

        if "doc_id" not in (reader.fieldnames or []):
            raise ValueError(
                f"{filename}: No se encontró doc_id. "
                f"Columnas: {reader.fieldnames}"
            )

        rows = list(reader)

        for index, row in enumerate(rows, start=2):
            if None in row:
                raise ValueError(
                    f"{filename}: Registro {index} "
                    f"contiene columnas adicionales: {row[None]}"
                )

            if any(value is None for value in row.values()):
                raise ValueError(
                    f"{filename}: Registro {index} incompleto"
                )

        return rows, reader.fieldnames



def build_gold():

    rows_a, fields_a = read_csv("annotation_A.csv", ";")
    rows_b, fields_b = read_csv("annotation_B.csv", ";")
    sample, _ = read_csv("sample_50.csv", ",")

    if fields_a != fields_b:
        raise ValueError("Los esquemas no coinciden")

    if len(rows_a) != 25 or len(rows_b) != 25:
        raise ValueError("Cada persona debe anotar 25 libros")

    rows = rows_a + rows_b

    ids = [row["doc_id"] for row in rows]

    if len(set(ids)) != 50:
        raise ValueError("Existen documentos duplicados")

    expected_ids = {row["doc_id"] for row in sample}

    if set(ids) != expected_ids:
        raise ValueError("Los documentos no coinciden con la muestra")

    rows.sort(key=lambda row: row["doc_id"])

    with (DIRECTORY / "gold_extraction.csv").open(
        "w", encoding="utf-8", newline=""
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=fields_a
        )

        writer.writeheader()
        writer.writerows(rows)

    print("Gold Standard generado correctamente")
    print("Total de documentos:", len(rows))


if __name__ == "__main__":

    build_gold()