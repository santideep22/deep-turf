import json
import re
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

def actualizar():
    solicitud = Request(URL, headers={
        "User-Agent": "DeepTurf/1.0"
    })

    with urlopen(solicitud, timeout=60) as respuesta:
        html = respuesta.read().decode(
            respuesta.headers.get_content_charset() or "utf-8"
        )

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

    with open("carreras.json", "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)

    print("Carreras obtenidas:", len(carreras))

if __name__ == "__main__":
    actualizar()
