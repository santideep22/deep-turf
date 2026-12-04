from urllib.request import urlopen, Request
from datetime import datetime
from zoneinfo import ZoneInfo

FUENTES = {
    "Palermo": "https://www.palermo.com.ar/",
    "San Isidro": "https://hipodromosanisidro.com/",
    "La Plata": "https://www.hipodromolaplata.gba.gov.ar/"
}

def actualizar():
    fecha = datetime.now(
        ZoneInfo("America/Argentina/Buenos_Aires")
    )
    print("DEEP TURF - Control de fuentes")
    print(fecha.isoformat())

    for nombre, url in FUENTES.items():
        try:
            solicitud = Request(
                url,
                headers={"User-Agent": "DeepTurf/1.0"}
            )
            with urlopen(solicitud, timeout=20) as respuesta:
                print(nombre, respuesta.status)
        except Exception as error:
            print(nombre, "Error:", error)

if __name__ == "__main__":
    actualizar()
