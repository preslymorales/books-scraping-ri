# M2 — Downloader

## Propósito
Descargar y conservar los HTML originales de las fichas de libros.

## Entradas
- data/processed/urls.csv
- Campos necesarios: doc_id y source_url.

## Salidas
- HTML originales en data/raw/books/
- Registro crawl_log.csv

## Campos del registro
- doc_id
- source_url
- final_url
- status
- http_status
- fetched_at
- elapsed_ms
- bytes
- html_path
- sha256
- error

## Restricciones
- Solicitudes secuenciales.
- Pausa mínima de un segundo entre solicitudes.
- Timeout definido.
- Reintentos limitados con espera creciente.
- Respetar Retry-After y detenerse ante limitaciones.
- No descargar imágenes.
- Reutilizar archivos válidos existentes.

## Manejo de errores
Registrar los fallos sin guardar páginas de error como libros válidos.

## Criterios de aceptación
- Conservar los bytes originales.
- Asociar cada HTML con su doc_id.
- Verificar el tipo de contenido.
- Calcular SHA-256.
- Permitir reanudar la descarga.
- Calcular la cobertura de adquisición.

## Pruebas previstas
- Respuesta válida.
- Timeout.
- HTTP 404.
- HTTP 429.
- Contenido no HTML.
- Reanudación.
- Fallo de escritura.

## Responsables
- Desarrollo — integrante B.
- Revisión independiente — integrante A, pendiente.
