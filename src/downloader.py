
from pathlib import Path
from hashlib import sha256
import re
from bs4 import BeautifulSoup

def guardar_ficha(respuesta, doc_id, carpeta="data/raw/books"):

    # Validar identificador
    if not re.fullmatch(r"[0-9a-f]{64}", doc_id):
        raise ValueError("doc_id inválido")

    # Validar estado HTTP
    if respuesta.status_code != 200:
        raise ValueError(f"HTTP {respuesta.status_code}")

    # Validar tipo de contenido
    tipo = respuesta.headers.get("Content-Type", "").lower()

    if "text/html" not in tipo:
        raise ValueError("La respuesta no es HTML")

    # Comprobar que parece una ficha de libro
    soup = BeautifulSoup(respuesta.content, "html.parser")

    if not soup.select_one("div.product_main h1"):
        raise ValueError("No se encontró el título de la ficha")

    # Preparar archivo
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)

    ruta = carpeta / f"{doc_id}.html"

    contenido = respuesta.content
    checksum = sha256(contenido).hexdigest()

    # Evitar sobrescribir una captura diferente
    if ruta.exists():
        if ruta.read_bytes() != contenido:
            raise FileExistsError("Ya existe una captura diferente")
    else:
        ruta.write_bytes(contenido)

    return {
        "html_path": str(ruta),
        "bytes": len(contenido),
        "sha256": checksum
    }

import time
import requests
from urllib.parse import urlsplit

def obtener_ficha(url, solicitar=None, esperar=time.sleep):
    partes = urlsplit(url)

    if partes.scheme != "https" or partes.netloc != "books.toscrape.com":
        raise ValueError("URL fuera del sitio permitido")

    if solicitar is None:
        solicitar = requests.get

    max_intentos = 3

    for intento in range(max_intentos):
        esperar(2 ** intento)

        try:
            respuesta = solicitar(
                url,
                timeout=20,
                allow_redirects=False
            )

        except (requests.Timeout, requests.ConnectionError):
            if intento == max_intentos - 1:
                raise
            continue

        if respuesta.status_code == 429:
            limite = respuesta.headers.get("Retry-After", "no indicado")
            raise RuntimeError(f"Solicitud limitada. Retry-After: {limite}")

        if respuesta.status_code == 503 and "Retry-After" in respuesta.headers:
            raise RuntimeError("Servicio limitado. Respetar Retry-After.")

        if respuesta.status_code >= 500 and intento < max_intentos - 1:
            continue

        respuesta.raise_for_status()

        if respuesta.status_code != 200:
            raise ValueError(f"Estado HTTP inesperado: {respuesta.status_code}")

        return respuesta

import csv

CAMPOS_LOG = [
    "doc_id",
    "source_url",
    "final_url",
    "status",
    "http_status",
    "fetched_at",
    "elapsed_ms",
    "bytes",
    "html_path",
    "sha256",
    "error"
]

def registrar_descarga(registro, ruta_log):
    ruta_log = Path(ruta_log)
    ruta_log.parent.mkdir(parents=True, exist_ok=True)

    escribir_cabecera = (
        not ruta_log.exists() or ruta_log.stat().st_size == 0
    )

    with ruta_log.open("a", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(
            archivo,
            fieldnames=CAMPOS_LOG
        )

        if escribir_cabecera:
            escritor.writeheader()

        escritor.writerow(registro)

from datetime import datetime, timezone

def procesar_ficha(fila, ruta_log="data/processed/crawl_log.csv"):
    inicio = time.perf_counter()

    registro = {
        "doc_id": fila["doc_id"],
        "source_url": fila["source_url"],
        "status": "error",
        "error": ""
    }

    try:
        respuesta = obtener_ficha(fila["source_url"])

        registro.update({
            "final_url": respuesta.url,
            "http_status": respuesta.status_code,
            "fetched_at": datetime.now(timezone.utc).isoformat()
        })

        datos = guardar_ficha(respuesta, fila["doc_id"])
        registro.update(datos)
        registro["status"] = "ok"

    except (requests.RequestException, ValueError, OSError, RuntimeError) as error:
        registro["error"] = str(error)

        respuesta_error = getattr(error, "response", None)
        if respuesta_error is not None:
            registro["http_status"] = respuesta_error.status_code

    registro["elapsed_ms"] = round(
        (time.perf_counter() - inicio) * 1000, 2
    )

    registrar_descarga(registro, ruta_log)
    return registro

def descargar_reanudable(
    fila,
    ruta_log="data/processed/crawl_log.csv"
):
    ruta_log = Path(ruta_log)

    if ruta_log.exists():
        with ruta_log.open(encoding="utf-8", newline="") as archivo:
            historial = list(csv.DictReader(archivo))

        for registro in reversed(historial):
            if (
                registro["doc_id"] == fila["doc_id"]
                and registro["source_url"] == fila["source_url"]
                and registro["status"] in {"ok", "reutilizado"}
            ):
                ruta = Path(registro["html_path"])

                if not ruta.is_file():
                    raise ValueError("Falta el HTML registrado")

                contenido = ruta.read_bytes()
                checksum = sha256(contenido).hexdigest()

                if (
                    checksum != registro["sha256"]
                    or len(contenido) != int(registro["bytes"])
                ):
                    raise ValueError("El HTML registrado fue modificado")

                reutilizado = registro.copy()
                reutilizado["status"] = "reutilizado"
                reutilizado["elapsed_ms"] = 0
                registrar_descarga(reutilizado, ruta_log)

                return reutilizado

    return procesar_ficha(fila, ruta_log)

def procesar_lote(filas, limite=5):
    resultados = []

    for fila in filas[:limite]:
        try:
            registro = descargar_reanudable(fila)
            resultados.append(registro)

            print(
                len(resultados),
                "| Estado:", registro["status"]
            )

            if registro["status"] == "error":
                print("Descarga detenida:", registro["error"])
                break

        except (ValueError, OSError) as error:
            print("Proceso detenido:", error)
            break

    return resultados
