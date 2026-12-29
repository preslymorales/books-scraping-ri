# M1 — Crawler

## Propósito
Descubrir las URLs de las fichas de Books to Scrape mediante la paginación del catálogo.

## Entradas
- URL inicial: https://books.toscrape.com/
- HTML del catálogo.

## Salidas
- URLs únicas de las fichas.
- HTML del catálogo almacenados localmente.
- Manifiesto urls.csv.

## Campos del manifiesto
- doc_id: identificador SHA-256 de la URL.
- source_url: URL de la ficha.
- catalogue_url: página de origen.
- discovered_at: fecha y hora de registro en UTC.

## Restricciones
- Navegar únicamente dentro del sitio permitido.
- Respetar las indicaciones de acceso.
- Esperar al menos un segundo entre solicitudes.
- No descargar imágenes.
- Evitar páginas repetidas y ciclos.

## Manejo de errores
Detener el recorrido y registrar la URL y el error si falla la adquisición.

## Criterios de aceptación
- Recorrer el catálogo hasta la última página.
- Obtener fichas únicas.
- Guardar los HTML locales.
- Generar un manifiesto reproducible.

## Pruebas previstas
- Enlaces relativos.
- Paginación.
- Última página.
- Enlaces externos.
- Duplicados y ciclos.
- Errores HTTP.

## Responsables
- Desarrollo: integrante A.
- Revisión independiente: integrante B, pendiente de registrar.
