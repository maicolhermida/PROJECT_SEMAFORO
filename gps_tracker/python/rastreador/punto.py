"""Clase PuntoGPS: un lugar donde estuvimos (latitud, longitud, hora...)."""
import math
from dataclasses import dataclass
from typing import Optional

RADIO_TIERRA_M = 6_371_000  # radio medio de la Tierra en metros


@dataclass(frozen=True)
class PuntoGPS:
    """Un punto del recorrido. Es inmutable: una vez creado no cambia."""

    latitud: float              # grados, + Norte / - Sur
    longitud: float             # grados, + Este  / - Oeste
    hora: str = ""              # "hh:mm:ss" en UTC, como la da el GPS
    satelites: Optional[int] = None
    altitud: Optional[float] = None   # metros sobre el nivel del mar
    velocidad_kmh: Optional[float] = None

    def distancia_a(self, otro: "PuntoGPS") -> float:
        """Distancia en metros hasta otro punto (formula de Haversine)."""
        lat1, lat2 = math.radians(self.latitud), math.radians(otro.latitud)
        dlat = lat2 - lat1
        dlon = math.radians(otro.longitud - self.longitud)
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        return 2 * RADIO_TIERRA_M * math.asin(math.sqrt(a))

    def __str__(self) -> str:
        return f"({self.latitud:.6f}, {self.longitud:.6f}) {self.hora}"
