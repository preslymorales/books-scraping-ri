# Bitácora de revisiones (Review Log)

| Módulo | PR | Rama | Revisor | Ronda | Decisión | Commit revisado | Pruebas / Evidencia | Observaciones |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| M1 — Crawler | #1 | `feature/m1-crawler` | Persona B | 1 | Request Changes | `39e4a7f` | Revisión de diff y contrato M1 | Ajustes solicitados en RC |
| M1 — Crawler | #1 | `feature/m1-crawler` | Persona B | 2 | Approve | `c6e5599` (+ `tests/test_crawler_review.py`) | `py -m pytest tests/test_crawler_review.py -v`| 
| M3 — Extractor clásico | #3 | `classical-scraper` | Persona B | 1 | Request Changes | `c953f4e` | 7 pruebas aprobadas y 2 fallidas | Descripción incompleta y UPC duplicados no reportados |
| M3 — Extractor clásico | #3 | `classical-scraper` | Persona B | 2 | Approve | `5bd870b` | `python -m pytest tests/test_classical_scraper_review.py -v` | Correcciones revisadas y aprobadas |
Vigilar `obtener_html_http` (`bytes`) y `__pycache__` |