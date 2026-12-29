import pytest
import requests
from unittest.mock import Mock
from pathlib import Path
from src import downloader as d

URL = "https://books.toscrape.com/catalogue/libro/index.html"
DOC_ID = "a" * 64

def crear_respuesta(estado=200, tipo="text/html"):
    respuesta = requests.Response()
    respuesta.status_code = estado
    respuesta.url = URL
    respuesta.headers["Content-Type"] = tipo
    respuesta._content = b'<div class="product_main"><h1>Libro</h1></div>'
    return respuesta

def test_respuesta_valida(tmp_path):
    respuesta = crear_respuesta()
    datos = d.guardar_ficha(respuesta, DOC_ID, tmp_path)

    assert Path(datos["html_path"]).read_bytes() == respuesta.content
    assert datos["bytes"] == len(respuesta.content)
    assert len(datos["sha256"]) == 64

def test_timeout():
    solicitar = Mock(side_effect=requests.Timeout())

    with pytest.raises(requests.Timeout):
        d.obtener_ficha(URL, solicitar=solicitar, esperar=lambda _: None)

    assert solicitar.call_count == 3

def test_http_404():
    solicitar = Mock(return_value=crear_respuesta(404))

    with pytest.raises(requests.HTTPError):
        d.obtener_ficha(URL, solicitar=solicitar, esperar=lambda _: None)

    assert solicitar.call_count == 1

def test_http_429():
    respuesta = crear_respuesta(429)
    respuesta.headers["Retry-After"] = "60"
    solicitar = Mock(return_value=respuesta)

    with pytest.raises(RuntimeError, match="limitada"):
        d.obtener_ficha(URL, solicitar=solicitar, esperar=lambda _: None)

    assert solicitar.call_count == 1

def test_contenido_no_html(tmp_path):
    respuesta = crear_respuesta(tipo="application/json")

    with pytest.raises(ValueError, match="HTML"):
        d.guardar_ficha(respuesta, DOC_ID, tmp_path)

def test_reanudacion(tmp_path, monkeypatch):
    respuesta = crear_respuesta()
    datos = d.guardar_ficha(respuesta, DOC_ID, tmp_path / "books")

    ruta_log = tmp_path / "crawl_log.csv"
    fila = {"doc_id": DOC_ID, "source_url": URL}

    d.registrar_descarga(
        {**fila, **datos, "status": "ok"},
        ruta_log
    )

    solicitud = Mock(side_effect=AssertionError("Solicitud inesperada"))
    monkeypatch.setattr(d, "obtener_ficha", solicitud)

    resultado = d.descargar_reanudable(fila, ruta_log)

    assert resultado["status"] == "reutilizado"
    solicitud.assert_not_called()

def test_fallo_escritura(tmp_path, monkeypatch):
    def escritura_fallida(self, contenido):
        raise OSError("Disco lleno")

    monkeypatch.setattr(Path, "write_bytes", escritura_fallida)

    with pytest.raises(OSError, match="Disco lleno"):
        d.guardar_ficha(crear_respuesta(), DOC_ID, tmp_path)
