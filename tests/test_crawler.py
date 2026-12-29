from src.crawler import extraer_enlaces_catalogo

BASE = "https://books.toscrape.com/"

def test_enlace_relativo():
    html = """
    <article class="product_pod">
        <h3><a href="catalogue/libro-1/index.html">Libro</a></h3>
    </article>
    """
    urls, siguiente = extraer_enlaces_catalogo(html, BASE)

    assert urls == [BASE + "catalogue/libro-1/index.html"]
    assert siguiente is None

def test_paginacion():
    html = '<li class="next"><a href="page-3.html">Next</a></li>'

    _, siguiente = extraer_enlaces_catalogo(
        html, BASE + "catalogue/page-2.html"
    )

    assert siguiente == BASE + "catalogue/page-3.html"

def test_enlace_externo():
    html = """
    <article class="product_pod">
        <h3><a href="https://example.com/libro">Externo</a></h3>
    </article>
    <li class="next"><a href="https://example.com/">Next</a></li>
    """
    urls, siguiente = extraer_enlaces_catalogo(html, BASE)

    assert urls == []
    assert siguiente is None

def test_ultima_pagina():
    urls, siguiente = extraer_enlaces_catalogo(
        "<html><body></body></html>", BASE
    )

    assert urls == []
    assert siguiente is None

import requests
from src.crawler import recorrer_catalogo

def test_ciclo_y_duplicados():
    paginas = {
        BASE: """
            <article class="product_pod">
                <h3><a href="catalogue/libro-1/index.html">Libro</a></h3>
            </article>
            <article class="product_pod">
                <h3><a href="catalogue/libro-1/index.html">Repetido</a></h3>
            </article>
            <li class="next"><a href="catalogue/page-2.html">Next</a></li>
        """,
        BASE + "catalogue/page-2.html": """
            <li class="next"><a href="page-2.html">Next</a></li>
        """
    }

    resultado = recorrer_catalogo(BASE, paginas.__getitem__)

    assert len(resultado["visitadas"]) == 2
    assert len(resultado["libros"]) == 1
    assert resultado["duplicados"] == 1
    assert resultado["errores"] == []


def test_error_http():
    def obtener_html_fallido(url):
        raise requests.HTTPError("404 Not Found")

    resultado = recorrer_catalogo(BASE, obtener_html_fallido)

    assert len(resultado["errores"]) == 1
    assert len(resultado["visitadas"]) == 0
    assert resultado["errores"][0]["error"] == "404 Not Found"
