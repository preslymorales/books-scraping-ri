from decimal import Decimal
from src.classical_scraper import extraer_libro
import pytest
import csv
from src.classical_batch import procesar_manifiesto
from hashlib import sha256

URL = "https://books.toscrape.com/catalogue/libro-1/index.html"
DOC_ID = "a" * 64

HTML = """
<div class="product_main">
    <h1>Libro de poesía</h1>
    <p class="star-rating Three"></p>
</div>

<ul class="breadcrumb">
    <li><a>Books</a></li>
    <li><a>Poetry</a></li>
</ul>

<div id="product_description"><h2>Product Description</h2></div>
<p>Una colección de poemas.</p>

<div class="item active">
    <img src="../../media/portada.jpg">
</div>

<table>
    <tr><th>UPC</th><td>001abc</td></tr>
    <tr><th>Price (incl. tax)</th><td>£12.50</td></tr>
    <tr><th>Availability</th><td>In stock (0 available)</td></tr>
    <tr><th>Number of reviews</th><td>0</td></tr>
</table>
"""

def test_descripcion_completa():
    html = HTML.replace(
        "<p>Una colección de poemas.</p>",
        """
        <p>Una colección de poemas.</p>
        <p>Incluye poesía clásica y contemporánea.</p>
        """
    )

    datos, errores = extraer_libro(html, DOC_ID, URL)

    assert datos["description"] == (
        "Una colección de poemas. "
        "Incluye poesía clásica y contemporánea."
    )

    assert not any(
        e["campo"] == "description" for e in errores
    )

def test_upc_duplicado(tmp_path):
    carpeta_html = tmp_path / "books"
    carpeta_html.mkdir()

    manifiesto = tmp_path / "urls.csv"
    salida = tmp_path / "processed"
    ruta_log = tmp_path / "crawl_log.csv"

    doc_ids = ["a" * 64, "b" * 64]

    # Crear los HTML primero
    for doc_id in doc_ids:
        (carpeta_html / f"{doc_id}.html").write_bytes(
            HTML.encode("utf-8")
        )

    with manifiesto.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(
            archivo, fieldnames=["doc_id", "source_url"]
        )
        escritor.writeheader()
        for doc_id in doc_ids:
            escritor.writerow({"doc_id": doc_id, "source_url": URL})

    # Registrar los hashes después de crear los archivos
    with ruta_log.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(
            archivo,
            fieldnames=["doc_id", "source_url", "status", "sha256"]
        )
        escritor.writeheader()

        for doc_id in doc_ids:
            contenido = (carpeta_html / f"{doc_id}.html").read_bytes()
            escritor.writerow({
                "doc_id": doc_id,
                "source_url": URL,
                "status": "ok",
                "sha256": sha256(contenido).hexdigest()
            })

    total, _ = procesar_manifiesto(
        manifiesto, carpeta_html, salida, crawl_log=ruta_log
    )

    with (salida / "books_classical.csv").open(
        encoding="utf-8", newline=""
    ) as archivo:
        libros = list(csv.DictReader(archivo))

    with (salida / "classical_errors.csv").open(
        encoding="utf-8", newline=""
    ) as archivo:
        errores = list(csv.DictReader(archivo))

    assert total == 2
    assert len(libros) == 2
    assert {libro["doc_id"] for libro in libros} == set(doc_ids)
    assert all(libro["book_id"] == "001abc" for libro in libros)
    assert any(
        error["campo"] == "book_id"
        and "duplicado" in error["error"].lower()
        for error in errores
    )

def test_doc_id_duplicado(tmp_path):
    manifiesto = tmp_path / "urls.csv"

    with manifiesto.open(
        "w", encoding="utf-8", newline=""
    ) as archivo:
        escritor = csv.DictWriter(
            archivo,
            fieldnames=["doc_id", "source_url"]
        )
        escritor.writeheader()

        escritor.writerows([
            {
                "doc_id": DOC_ID,
                "source_url": URL
            },
            {
                "doc_id": DOC_ID,
                "source_url": URL
            }
        ])

    with pytest.raises(
        ValueError,
        match="doc_id duplicados"
    ):
        procesar_manifiesto(
            manifiesto,
            tmp_path / "books",
            tmp_path / "processed"
        )