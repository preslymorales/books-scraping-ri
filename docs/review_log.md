# Bitácora de revisiones (Review Log)

| Módulo | PR | Rama | Revisor | Ronda | Decisión | Commit revisado | Pruebas / Evidencia | Observaciones |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| M1 — Crawler | #1 | `feature/m1-crawler` | Persona B | 1 | Request Changes | `39e4a7f` | Revisión de diff y contrato M1 | Ajustes solicitados en RC |
| M1 — Crawler | #1 | `feature/m1-crawler` | Persona B | 2 | Approve | `c6e5599` (+ `tests/test_crawler_review.py`) | `py -m pytest tests/test_crawler_review.py -v`| Vigilar `obtener_html_http` (`bytes`) y `__pycache__` |