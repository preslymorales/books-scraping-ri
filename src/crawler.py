from urllib.parse import urljoin, urldefrag, urlsplit
from bs4 import BeautifulSoup
import re

def extraer_enlaces_catalogo(html, url_base):
    pagina = BeautifulSoup(html, "html.parser")
    urls = []

    for enlace in pagina.select("article.product_pod h3 a[href]"):
        url = urldefrag(urljoin(url_base, enlace["href"]))[0]
        partes = urlsplit(url)

        if (
            partes.scheme == "https"
            and partes.netloc == "books.toscrape.com"
            and re.fullmatch(r"/catalogue/[^/]+/index\.html", partes.path)
        ):
            urls.append(url)

    siguiente = pagina.select_one("li.next a[href]")
    url_siguiente = None

    if siguiente:
        candidata = urldefrag(urljoin(url_base, siguiente["href"]))[0]
        partes = urlsplit(candidata)

        if (
            partes.scheme == "https"
            and partes.netloc == "books.toscrape.com"
            and re.fullmatch(r"/catalogue/page-\d+\.html", partes.path)
        ):
            url_siguiente = candidata

    return urls, url_siguiente

from collections import deque
import requests

def recorrer_catalogo(url_inicial, obtener_html):
    pendientes = deque([url_inicial])
    visitadas = set()
    libros = {}
    duplicados = 0
    errores = []

    while pendientes:
        url = pendientes.popleft()

        if url in visitadas:
            continue

        try:
            html = obtener_html(url)
            enlaces, siguiente = extraer_enlaces_catalogo(html, url)

            visitadas.add(url)

            for enlace in enlaces:
                if enlace in libros:
                    duplicados += 1
                else:
                    libros[enlace] = url

            if siguiente and siguiente not in visitadas:
                pendientes.append(siguiente)

        except (requests.RequestException, OSError, ValueError) as error:
            errores.append({"url": url, "error": str(error)})
            break

    return {
        "visitadas": visitadas,
        "libros": libros,
        "duplicados": duplicados,
        "errores": errores
    }

import time
import requests

def obtener_html_http(url):
    time.sleep(1)

    respuesta = requests.get(url, timeout=20)
    respuesta.raise_for_status()

    return respuesta.content