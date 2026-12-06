"""Clase Recorrido: la lista de todos los puntos por donde caminamos."""
import csv
from typing import List, Optional

from .punto import PuntoGPS


class Recorrido:
    """Guarda los puntos y sabe calcular cosas sobre ellos (COMPOSICION:
    un Recorrido 'tiene' muchos PuntoGPS)."""

    def __init__(self, distancia_minima_m: float = 1.0):
        self._puntos: List[PuntoGPS] = []
        self._distancia_total = 0.0
        self.distancia_minima_m = distancia_minima_m  # ignora el "temblor" del GPS quieto

    def agregar(self, punto: PuntoGPS) -> bool:
        """Agrega el punto si nos movimos lo suficiente. Devuelve True si lo agrego."""
        if self._puntos:
            paso = self._puntos[-1].distancia_a(punto)
            if paso < self.distancia_minima_m:
                return False
            self._distancia_total += paso
        self._puntos.append(punto)
        return True

    @property
    def puntos(self) -> List[PuntoGPS]:
        return list(self._puntos)  # copia: nadie de afuera puede danar la lista

    @property
    def distancia_total_m(self) -> float:
        return self._distancia_total

    @property
    def ultimo(self) -> Optional[PuntoGPS]:
        return self._puntos[-1] if self._puntos else None

    def latitudes(self) -> List[float]:
        return [p.latitud for p in self._puntos]

    def longitudes(self) -> List[float]:
        return [p.longitud for p in self._puntos]

    def __len__(self) -> int:
        return len(self._puntos)

    def guardar_csv(self, ruta: str) -> None:
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            escritor.writerow(["hora_utc", "latitud", "longitud", "satelites", "altitud_m"])
            for p in self._puntos:
                escritor.writerow([p.hora, f"{p.latitud:.7f}", f"{p.longitud:.7f}",
                                   p.satelites if p.satelites is not None else "",
                                   p.altitud if p.altitud is not None else ""])

    def guardar_mapa(self, ruta: str) -> None:
        """Mapa web interactivo (abre el .html en el navegador). Necesita 'folium'."""
        import folium
        if not self._puntos:
            raise ValueError("El recorrido esta vacio: no hay nada que dibujar")
        camino = [(p.latitud, p.longitud) for p in self._puntos]
        mapa = folium.Map(location=camino[0], zoom_start=18)
        folium.PolyLine(camino, color="blue", weight=4).add_to(mapa)
        folium.Marker(camino[0], tooltip="Inicio", icon=folium.Icon(color="green")).add_to(mapa)
        folium.Marker(camino[-1], tooltip="Fin", icon=folium.Icon(color="red")).add_to(mapa)
        mapa.save(ruta)
