# ============================================================
#  fuentes.py  -  De donde salen las frases del GPS
#
#  FuenteGPS        -> clase "mama" (abstracta): solo dice QUE hay que hacer
#  FuenteSerial     -> hija 1: lee el STM32 de verdad por el cable USB
#  FuenteSimulada   -> hija 2: un GPS de mentiras para probar sin la placa
#
#  Las dos hijas tienen el metodo leer_frase(). El resto del programa
#  no sabe cual de las dos esta usando: eso es POLIMORFISMO.
# ============================================================
import math
import random
import time
from abc import ABC, abstractmethod


class FuenteGPS(ABC):
    """Clase abstracta: no se puede crear un objeto de ella directamente."""

    @abstractmethod
    def leer_frase(self):
        """Debe devolver una frase de texto del GPS ('' si no llego nada)."""
        pass

    @abstractmethod
    def cerrar(self):
        pass


class FuenteSerial(FuenteGPS):
    """Lee lo que manda el STM32 por el puerto COM (el cable USB)."""

    def __init__(self, puerto, velocidad=115200):
        import serial   # libreria pyserial
        self._conexion = serial.Serial(puerto, velocidad, timeout=0.1)

    def leer_frase(self):
        datos = self._conexion.readline()               # lee hasta el Enter
        return datos.decode("ascii", errors="ignore").strip()

    def cerrar(self):
        self._conexion.close()


class FuenteSimulada(FuenteGPS):
    """Inventa a una persona caminando en circulo y crea frases $GPGGA
    iguales a las de un GPS real. Asi se prueba Python sin hardware."""

    def __init__(self, latitud_inicio=4.6584, longitud_inicio=-74.0937):
        self._lat0 = latitud_inicio
        self._lon0 = longitud_inicio
        self._segundo = 0

    def leer_frase(self):
        time.sleep(0.2)                     # una frase cada 0.2 s (5 veces mas rapido que real)
        self._segundo += 1

        # Caminar en circulo de 60 m de radio, avanzando ~1.4 m cada segundo
        angulo = self._segundo * 1.4 / 60
        norte = 60 * math.sin(angulo) + random.uniform(-0.5, 0.5)   # metros
        este = 60 * math.cos(angulo) - 60 + random.uniform(-0.5, 0.5)
        lat = self._lat0 + norte / 111320
        lon = self._lon0 + este / (111320 * math.cos(math.radians(self._lat0)))

        hora = time.strftime("%H%M%S", time.gmtime())
        return (f"$GPGGA,{hora}.00,{self._a_nmea(lat, 'N', 'S', 9)},"
                f"{self._a_nmea(lon, 'E', 'W', 10)},1,08,1.0,2600.0,M,0.0,M,,")

    def _a_nmea(self, grados, positivo, negativo, cifras):
        """Lo contrario del traductor: 4.6584 -> '0439.5040,N'"""
        letra = positivo if grados >= 0 else negativo
        grados = abs(grados)
        g = int(grados)
        minutos = (grados - g) * 60
        texto = f"{g * 100 + minutos:.4f}".zfill(cifras)   # rellena con ceros a la izquierda
        return texto + "," + letra

    def cerrar(self):
        pass
