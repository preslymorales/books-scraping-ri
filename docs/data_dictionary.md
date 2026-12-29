# Diccionario de datos

## Manifiesto urls.csv

| Campo | Tipo | Descripción |
|---|---|---|
| doc_id | str | SHA-256 de la URL de la ficha |
| source_url | str | URL de la ficha individual |
| catalogue_url | str | URL del catálogo de origen |
| discovered_at | datetime UTC | Fecha de registro del descubrimiento |

## Extracción de libros

| Campo | Tipo | Descripción |
|---|---|---|
| doc_id | str | Identificador del documento |
| book_id | str | UPC del libro |
| title | str | Título completo |
| category | str | Categoría específica |
| description | str o null | Descripción original |
| price | Decimal | Precio con impuestos |
| currency | str | Código de moneda, por ejemplo GBP |
| rating | int o null | Valoración de 1 a 5 |
| available_stock | int o null | Unidades disponibles |
| number_of_reviews | int o null | Número de reseñas |
| image_url | str o null | URL absoluta de la portada |
| source_url | str | URL de la ficha |
| scraped_at | datetime UTC | Fecha de extracción |

## Convenciones

- Los CSV se guardan en UTF-8.
- Los valores desconocidos se representan con campos vacíos.
- El cero es un valor válido.
- El UPC se conserva como texto.
- Los precios se procesan con precisión decimal.
- Las imágenes se referencian mediante URL.
