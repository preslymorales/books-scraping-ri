from bs4 import BeautifulSoup
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
from urllib.parse import urljoin
import re


def extraer_libro(html, doc_id, source_url):
    soup = BeautifulSoup(html, "html.parser")
    errores = []

    def registrar_error(campo, mensaje):
        errores.append({
            "doc_id": doc_id,
            "campo": campo,
            "error": mensaje
        })

    def texto(elemento):
        return elemento.get_text(" ", strip=True) if elemento else None

    def leer_fila(nombre):
        fila = soup.find("th", string=nombre)
        celda = fila.find_next_sibling("td") if fila else None
        return texto(celda)

    # Título y categoría
    title = texto(soup.select_one("div.product_main h1"))

    categorias = soup.select("ul.breadcrumb li a")
    category = texto(categorias[-1]) if categorias else None

    # Precio y moneda
    precio_texto = leer_fila("Price (incl. tax)")
    price = None
    currency = None

    if precio_texto:
        if precio_texto.startswith("£"):
            currency = "GBP"
            try:
                price = Decimal(precio_texto[1:].strip())
                if not price.is_finite() or price < 0:
                    raise ValueError("Precio inválido")
            except (InvalidOperation, ValueError):
                price = None
                registrar_error("price", "Precio inválido")
        else:
            registrar_error("currency", "Moneda desconocida")

    # Valoración
    mapa_rating = {
        "One": 1, "Two": 2, "Three": 3,
        "Four": 4, "Five": 5
    }

    elemento_rating = soup.select_one("p.star-rating")
    rating = None

    if elemento_rating:
        for clase in elemento_rating.get("class", []):
            if clase in mapa_rating:
                rating = mapa_rating[clase]
                break

    # Stock
    stock_texto = leer_fila("Availability") or ""
    coincidencia = re.search(r"(\d+)\s+available", stock_texto)
    available_stock = (
        int(coincidencia.group(1)) if coincidencia else None
    )

    # Descripción completa
    seccion = soup.find("div", id="product_description")
    parrafos = []

    if seccion:
        parrafos.extend(
            p.get_text(" ", strip=True)
            for p in seccion.find_all("p")
        )

        for elemento in seccion.next_siblings:
            if getattr(elemento, "name", None) is None:
                continue

            if elemento.name != "p":
                break

            parrafos.append(elemento.get_text(" ", strip=True))

    description = "\n\n".join(
        p for p in parrafos if p
    ) or None

    # URL de portada
    imagen = soup.select_one("div.item.active img")
    src = imagen.get("src") if imagen else None
    image_url = urljoin(source_url, src) if src else None

    # Reseñas
    texto_resenas = leer_fila("Number of reviews")
    number_of_reviews = None

    if texto_resenas is not None:
        try:
            number_of_reviews = int(texto_resenas)
            if number_of_reviews < 0:
                raise ValueError
        except ValueError:
            number_of_reviews = None
            registrar_error("number_of_reviews", "Valor inválido")

    datos = {
        "doc_id": doc_id,
        "book_id": leer_fila("UPC"),
        "title": title,
        "category": category,
        "description": description,
        "price": price,
        "currency": currency,
        "rating": rating,
        "available_stock": available_stock,
        "number_of_reviews": number_of_reviews,
        "image_url": image_url,
        "source_url": source_url,
        "scraped_at": datetime.now(timezone.utc).isoformat()
    }

    for campo, valor in datos.items():
        if campo == "description" and seccion is None:
            continue
        if valor is None and not any(
            e["campo"] == campo for e in errores
        ):
            registrar_error(campo, "Campo no encontrado o no reconocido")

    return datos, errores
