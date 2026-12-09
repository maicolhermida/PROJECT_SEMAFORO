# ============================================================
#  punto.py  -  Clase PuntoGPS
#  Un PuntoGPS es UN lugar donde estuve: latitud, longitud y hora.
# ============================================================
import math


class PuntoGPS:

    def __init__(self, latitud, longitud, hora="", satelites=0):
        self.latitud = latitud      # grados. Positivo = Norte, negativo = Sur
        self.longitud = longitud    # grados. Positivo = Este,  negativo = Oeste
        self.hora = hora            # "hh:mm:ss" (hora de Londres, UTC)
        self.satelites = satelites  # cuantos satelites ve el GPS

    def distancia_a(self, otro_punto):
        """Cuantos metros hay desde este punto hasta otro_punto.
        Usa la formula de Haversine (sirve porque la Tierra es redonda)."""
        radio_tierra = 6371000  # metros
        lat1 = math.radians(self.latitud)
        lat2 = math.radians(otro_punto.latitud)
        dlat = lat2 - lat1
        dlon = math.radians(otro_punto.longitud - self.longitud)
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        return 2 * radio_tierra * math.asin(math.sqrt(a))

    def __str__(self):
        # Esto es lo que se ve cuando hacemos print(punto)
        return f"Lat {self.latitud:.6f}, Lon {self.longitud:.6f}, hora {self.hora}, satelites {self.satelites}"
