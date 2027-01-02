from decimal import Decimal
from src.classical_scraper import extraer_libro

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

def test_extraccion_correcta():
    datos, errores = extraer_libro(HTML, DOC_ID, URL)

    assert datos["title"] == "Libro de poesía"
    assert datos["category"] == "Poetry"
    assert datos["book_id"] == "001abc"
    assert datos["price"] == Decimal("12.50")
    assert datos["currency"] == "GBP"
    assert datos["rating"] == 3
    assert datos["available_stock"] == 0
    assert datos["number_of_reviews"] == 0
    assert datos["description"] == "Una colección de poemas."
    assert datos["image_url"] == "https://books.toscrape.com/media/portada.jpg"
    assert errores == []

def test_descripcion_ausente():
    html = HTML.replace(
        '<div id="product_description"><h2>Product Description</h2></div>',
        ""
    )

    datos, errores = extraer_libro(html, DOC_ID, URL)

    assert datos["description"] is None
    assert not any(e["campo"] == "description" for e in errores)

def test_precio_invalido():
    html = HTML.replace("£12.50", "£abc")
    datos, errores = extraer_libro(html, DOC_ID, URL)

    assert datos["price"] is None
    assert any(e["campo"] == "price" for e in errores)

def test_rating_ausente():
    html = HTML.replace('<p class="star-rating Three"></p>', "")
    datos, errores = extraer_libro(html, DOC_ID, URL)

    assert datos["rating"] is None

def test_stock_desconocido():
    html = HTML.replace("In stock (0 available)", "Unknown")
    datos, errores = extraer_libro(html, DOC_ID, URL)

    assert datos["available_stock"] is None

def test_titulo_no_reconocido():
    html = HTML.replace('class="product_main"', 'class="otro_nombre"')
    datos, errores = extraer_libro(html, DOC_ID, URL)

    assert datos["title"] is None
    assert any(e["campo"] == "title" for e in errores)
