# Reglas de comparación de extracción

Estas reglas se aplicarán de forma idéntica
a M3 y M4.

| Campo | Regla |
|---|---|
| book_id | Comparación exacta como texto. |
| title | Normalizar espacios, convertir a minúsculas y eliminar signos de puntuación. |
| category | Normalizar espacios, convertir a minúsculas y eliminar signos de puntuación. |
| description | Texto completo, normalizando espacios, convirtiendo a minúsculas y eliminando signos de puntuación. |
| price | Comparación numérica decimal. |
| currency | Código ISO en mayúsculas. |
| rating | Entero entre 1 y 5. |
| available_stock | Entero no negativo. |
| number_of_reviews | Entero no negativo. |
| image_url | URL absoluta. |

## Valores ausentes

- Representar los campos ausentes como celdas vacías.
- Una celda vacía representa un valor nulo.
- El número cero no representa un valor nulo.
- No inventar información ausente.

## Descripciones

- No aceptar resúmenes.
- No aceptar paráfrasis.
- No eliminar contenido de la descripción original.
- Normalizar espacios, tabulaciones y saltos de línea.

## Evaluación

Las mismas reglas se utilizarán para comparar:

- books_classical.csv contra gold_extraction.csv.
- books_llm.csv contra gold_extraction.csv.