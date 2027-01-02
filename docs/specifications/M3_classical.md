# M3 — Extractor clásico

## Propósito
Extraer atributos de las fichas HTML mediante selectores y reglas deterministas.

## Entradas
- data/processed/urls.csv
- data/processed/crawl_log.csv
- HTML locales en data/raw/books/

## Salidas
- data/processed/books_classical.csv
- Registro de errores por documento y campo.

## Campos
- doc_id
- book_id
- title
- category
- description
- price
- currency
- rating
- available_stock
- number_of_reviews
- image_url
- source_url
- scraped_at

## Restricciones
- Trabajar únicamente con HTML locales.
- Conservar el UPC como texto.
- Usar Decimal para los precios.
- Representar los valores desconocidos como nulos.
- Conservar una fila por documento.
- No descargar imágenes.

## Criterios de aceptación
- Procesar todas las fichas válidas.
- Evitar duplicados de doc_id.
- Conservar descripciones completas.
- Registrar errores por campo.
- Informar UPC duplicados sin eliminarlos.

## Pruebas previstas
- Precio con símbolo monetario.
- Descripción ausente.
- Valoración ausente.
- Stock desconocido.
- URL relativa.
- Texto Unicode.
- Cambios de estructura HTML.

## Correcciones tras la revisión

- Se extraen todos los párrafos consecutivos de la descripción.
- Se detectan UPC duplicados y se registran en duplicate_upcs.csv.
- Se conservan todos los documentos con UPC repetidos.
- Se utiliza crawl_log.csv para verificar la adquisición y el SHA-256.
- Los doc_id duplicados del manifiesto detienen el procesamiento.

## Responsables
- Desarrollo — integrante A.
- Revisión — integrante B, pendiente.

## Reproducción

Desde la raíz del repositorio, disponer de `urls.csv` y de los HTML de M2 en
`data/raw/books/`. Instalar Beautiful Soup y pytest en el entorno Python.

```bash
python -m pytest tests/test_classical_scraper.py -q
python -m src.classical_batch --output-dir data/processed
```

El segundo comando genera `books_classical.csv` y `classical_errors.csv` en la
carpeta de salida. Sobrescribe esos archivos si ya existen. Se puede elegir otra
carpeta con `--output-dir`. Las rutas de entrada se configuran con `--manifest`
y `--html-dir`. El comando devuelve un código distinto de cero si registra errores.
