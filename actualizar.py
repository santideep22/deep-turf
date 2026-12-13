import json
import re
from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
from html.parser import HTMLParser

URL = "https://www.studbook.org.ar/reuniones/anotados"

class Tabla(HTMLParser):
    def __init__(self):
        super().__init__()
        self.filas = []
        self.fila = []
        self.celda = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.fila = []
        elif tag in ("td", "th"):
            self.celda = []

    def handle_data(self, data):
        if self.celda is not None:
            self.celda.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.celda is not None:
            self.fila.append(" ".join(" ".join(self.celda).split()))
            self.celda = None
        elif tag == "tr" and self.fila:
            self.filas.append(self.fila)

def descargar_anotados():
    solicitud = Request(URL, headers={"User-Agent": "DeepTurf/1.0"})
    for intento in range(3):
        try:
            with urlopen(solicitud, timeout=35) as respuesta:
                return respuesta.read().decode(
                    respuesta.headers.get_content_charset() or "utf-8"
                )
        except (URLError, TimeoutError) as error:
            transitorio = not isinstance(error, HTTPError) or error.code in {
                408, 429, 500, 502, 503, 504
            }
            print(f"Stud Book: intento {intento + 1}/3: {error}", flush=True)
            if not transitorio or intento == 2:
                raise
            sleep(5 * (2 ** intento))


def actualizar():
    html = descargar_anotados()

    tabla = Tabla()
    tabla.feed(html)

    hipodromos = {
        "ARG": "Palermo",
        "SIS": "San Isidro",
        "LPA": "La Plata"
    }

    carreras = {}

    for fila in tabla.filas:
        if len(fila) != 10:
            continue

        ejemplar, hip, fecha, numero, orden, distancia, categoria, condicion, pista, premio = fila

        if hip not in hipodromos:
            continue

        if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", fecha):
            continue

        if not numero.isdigit():
            continue

        clave = (fecha, hip, numero)

        if clave not in carreras:
            carreras[clave] = {
                "fecha": fecha,
                "hipodromo": hipodromos[hip],
                "numero": int(numero),
                "premio": premio,
                "distancia": distancia,
                "pista": pista,
                "categoria": categoria,
                "condicion": condicion,
                "estado": "Anotados",
                "ejemplares": []
            }

        carreras[clave]["ejemplares"].append({
            "nombre": ejemplar,
            "orden_fuente": orden
        })

    if not carreras:
        raise RuntimeError("No se encontraron carreras validas")

    datos = {
        "actualizado": datetime.now(
            ZoneInfo("America/Argentina/Buenos_Aires")
        ).isoformat(),
        "fuente": URL,
        "carreras": sorted(
            carreras.values(),
            key=lambda c: (
                datetime.strptime(c["fecha"], "%d/%m/%Y"),
                c["hipodromo"],
                c["numero"]
            )
        )
    }

    temporal = Path("carreras.json.tmp")
    with temporal.open("w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)
    temporal.replace("carreras.json")

    print("Carreras obtenidas:", len(carreras))

if __name__ == "__main__":
    actualizar()
