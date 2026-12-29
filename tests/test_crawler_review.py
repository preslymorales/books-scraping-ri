from types import SimpleNamespace
from urllib.parse import urlsplit
import requests

import src.crawler as crawler_mod

BASE = "https://books.toscrape.com/"


def test_obtener_html_http_espera_y_timeout(monkeypatch):
    """Comprueba la pausa de 1s y que se pase timeout=20 a requests.get."""
    sleeps = []
    llamadas = []

    def fake_sleep(segundos):
        sleeps.append(segundos)

    def fake_get(url, timeout):
        llamadas.append((url, timeout))
        return SimpleNamespace(
            content=b"<html><body>ok</body></html>",
            raise_for_status=lambda: None,
        )

    monkeypatch.setattr(crawler_mod.time, "sleep", fake_sleep)
    monkeypatch.setattr(crawler_mod.requests, "get", fake_get)

    contenido = crawler_mod.obtener_html_http(BASE)

    assert contenido == b"<html><body>ok</body></html>"
    assert sleeps == [1]
    assert llamadas == [(BASE, 20)]


def test_obtener_html_http_propaga_error_http(monkeypatch):
    """Verifica que un fallo HTTP dispare HTTPError sin tragarlo."""
    def fake_get(url, timeout):
        def boom():
            raise requests.HTTPError("503 Service Unavailable")
        return SimpleNamespace(content=b"", raise_for_status=boom)

    monkeypatch.setattr(crawler_mod.time, "sleep", lambda _: None)
    monkeypatch.setattr(crawler_mod.requests, "get", fake_get)

    try:
        crawler_mod.obtener_html_http(BASE)
        assert False, "Debió lanzar HTTPError"
    except requests.HTTPError as exc:
        assert "503" in str(exc)