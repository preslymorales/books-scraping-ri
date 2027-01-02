# Gold Standard de extracción

## Objetivo

Construir un conjunto de referencia mediante
anotación manual de 50 fichas de Books to Scrape.

## Selección de documentos

- Método: muestreo aleatorio sin reemplazo.
- Semilla: 42.
- Orden inicial: doc_id ascendente.
- Tamaño de muestra: 50 documentos.
- Fuente: crawl_log.csv.
- Archivo: sample_50.csv.

## Distribución del trabajo

Persona A:
- Anotar 25 documentos.
- Verificar los 25 documentos de B.

Persona B:
- Anotar 25 documentos.
- Verificar los 25 documentos de A.

## Procedimiento

1. Abrir los HTML originales.
2. Identificar manualmente los diez atributos.
3. Registrar los valores observados.
4. Realizar la revisión cruzada.
5. Registrar y resolver desacuerdos.
6. Consolidar gold_extraction.csv.
7. Congelar el conjunto de referencia.

## Independencia

No se utilizarán los resultados de Beautiful Soup
ni del LLM para completar las anotaciones.

Los documentos de la muestra no se utilizarán
para ajustar selectores ni prompts.

## Resultados

- Categorías representadas: pendiente.
- Documentos con campos ausentes: pendiente.
- Documentos anotados: pendiente.
- Documentos verificados: pendiente.
- Desacuerdos encontrados: pendiente.
- Desacuerdos resueltos: pendiente.
- Fecha de congelación: pendiente.