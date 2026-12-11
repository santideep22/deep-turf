
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

def enriquecer_carreras():
    ruta = Path("carreras.json")
    datos = json.loads(ruta.read_text(encoding="utf-8"))

    for carrera in datos["carreras"]:
        for caballo in carrera["ejemplares"]:
            caballo.setdefault("estadisticas", {
                "jockey": None,
                "cuidador": None,
                "stud": None,
                "edad": None,
                "sexo": None,
                "peso_corporal": None,
                "kilos_asignados": None,
                "pedigree": None,
                "dias_sin_correr": None,
                "carreras_corridas": None,
                "victorias": None,
                "ultimas_actuaciones": [],
                "rendimiento_distancia": None,
                "rendimiento_pista": None,
                "mejor_tiempo": None,
                "fuentes": []
            })

        carrera.setdefault("pronostico_deep", {
            "candidato": None,
            "enemigo": None,
            "sorpresa": None,
            "estado": "Datos pendientes"
        })

    datos["estructura_estadisticas_actualizada"] = datetime.now(
        ZoneInfo("America/Argentina/Buenos_Aires")
    ).isoformat()

    salida = Path("carreras_enriquecidas.json")
    salida.write_text(
        json.dumps(datos, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Estructura de estadisticas generada")

if __name__ == "__main__":
    enriquecer_carreras()
