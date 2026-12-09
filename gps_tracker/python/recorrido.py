# ============================================================
#  recorrido.py  -  Clase Recorrido
#  Un Recorrido TIENE muchos PuntoGPS (eso se llama COMPOSICION).
# ============================================================


class Recorrido:

    def __init__(self):
        self._puntos = []          # lista privada (ENCAPSULAMIENTO): se usa con los metodos
        self._distancia = 0.0      # metros caminados

    def agregar(self, punto):
        """Agrega un punto. Si no me movi ni 1 metro, lo ignora
        (el GPS 'tiembla' un poquito aunque estes quieto)."""
        if len(self._puntos) > 0:
            ultimo = self._puntos[-1]
            paso = ultimo.distancia_a(punto)
            if paso < 1.0:
                return
            self._distancia += paso
        self._puntos.append(punto)

    def cantidad(self):
        return len(self._puntos)

    def distancia(self):
        return self._distancia

    def ultimo(self):
        return self._puntos[-1]

    def latitudes(self):
        return [p.latitud for p in self._puntos]

    def longitudes(self):
        return [p.longitud for p in self._puntos]

    def guardar(self, nombre_archivo):
        """Guarda los puntos en un archivo .csv (se abre con Excel)."""
        with open(nombre_archivo, "w") as archivo:
            archivo.write("hora,latitud,longitud,satelites\n")
            for p in self._puntos:
                archivo.write(f"{p.hora},{p.latitud:.7f},{p.longitud:.7f},{p.satelites}\n")
