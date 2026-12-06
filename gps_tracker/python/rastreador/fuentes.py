"""De donde salen las frases NMEA.

ABSTRACCION + POLIMORFISMO: el resto del programa solo conoce FuenteGPS
y le pide .leer_linea(). No le importa si viene del STM32 de verdad,
de un archivo o de un GPS inventado (simulacion).
"""
import math
import random
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
from typing import Optional

from .nmea import calcular_checksum


class FuenteGPS(ABC):
    """Clase base de todas las fuentes. Se puede usar con 'with'."""

    @abstractmethod
    def abrir(self) -> None: ...

    @abstractmethod
    def leer_linea(self) -> Optional[str]:
        """Devuelve una frase NMEA, '' si por ahora no hay nada, o None si se acabo."""

    @abstractmethod
    def cerrar(self) -> None: ...

    def __enter__(self):
        self.abrir()
        return self

    def __exit__(self, *_):
        self.cerrar()


class FuenteSerial(FuenteGPS):
    """Lee el STM32 por el puerto serie (COM3 en Windows, /dev/ttyACM0 en Linux)."""

    def __init__(self, puerto: str, baudios: int = 115200):
        self.puerto = puerto
        self.baudios = baudios
        self._serial = None

    def abrir(self) -> None:
        import serial  # pyserial; se importa aqui para que la simulacion no lo necesite
        self._serial = serial.Serial(self.puerto, self.baudios, timeout=0.05)

    def leer_linea(self) -> Optional[str]:
        datos = self._serial.readline()
        return datos.decode("ascii", errors="ignore").strip()

    def cerrar(self) -> None:
        if self._serial and self._serial.is_open:
            self._serial.close()

    @staticmethod
    def listar_puertos() -> list:
        from serial.tools import list_ports
        return [f"{p.device}  ->  {p.description}" for p in list_ports.comports()]


class FuenteArchivo(FuenteGPS):
    """Repite un recorrido guardado en un archivo .nmea (una frase por linea)."""

    def __init__(self, ruta: str, pausa_s: float = 0.05):
        self.ruta = ruta
        self.pausa_s = pausa_s
        self._archivo = None

    def abrir(self) -> None:
        self._archivo = open(self.ruta, encoding="ascii", errors="ignore")

    def leer_linea(self) -> Optional[str]:
        linea = self._archivo.readline()
        if not linea:
            return None
        time.sleep(self.pausa_s)
        return linea.strip()

    def cerrar(self) -> None:
        if self._archivo:
            self._archivo.close()


class FuenteSimulada(FuenteGPS):
    """Un GPS de mentiras: inventa a alguien caminando en circulos.

    Genera frases $GPGGA y $GPRMC de verdad (con checksum), asi que el
    parser se prueba igual que con el hardware.
    """

    VELOCIDAD_MS = 1.4  # una persona caminando: ~5 km/h

    def __init__(self, lat0: float = 4.6584, lon0: float = -74.0937,
                 pausa_s: float = 0.2, max_puntos: Optional[int] = None, semilla: int = 7):
        self.lat0, self.lon0 = lat0, lon0
        self.pausa_s = pausa_s          # 0.2 s reales = 1 s de caminata (va 5x rapido)
        self.max_puntos = max_puntos
        self._azar = random.Random(semilla)
        self._pendientes: list = []
        self._n = 0
        self._hora = datetime.now(timezone.utc).replace(microsecond=0)

    def abrir(self) -> None:
        self._n = 0

    def cerrar(self) -> None:
        pass

    def leer_linea(self) -> Optional[str]:
        if self._pendientes:
            return self._pendientes.pop(0)
        if self.max_puntos is not None and self._n >= self.max_puntos:
            return None
        time.sleep(self.pausa_s)
        lat, lon = self._posicion(self._n)
        hora = self._hora + timedelta(seconds=self._n)
        self._pendientes = [self._frase_gga(lat, lon, hora), self._frase_rmc(lat, lon, hora)]
        self._n += 1
        return self._pendientes.pop(0)

    # ---- partes privadas -------------------------------------------------
    def _posicion(self, n: int):
        """Camino en forma de 'flor' alrededor del punto de inicio, con un poco de ruido."""
        s = n * self.VELOCIDAD_MS                       # metros recorridos
        ang = s / 150.0                                 # avanza ~1 vuelta cada 900 m
        radio = 80 + 40 * math.sin(3 * ang)             # forma de flor de 3 petalos
        este = radio * math.cos(ang) - 80 + self._azar.gauss(0, 0.3)
        norte = radio * math.sin(ang) + self._azar.gauss(0, 0.3)
        lat = self.lat0 + norte / 111_320
        lon = self.lon0 + este / (111_320 * math.cos(math.radians(self.lat0)))
        return lat, lon

    @staticmethod
    def _a_nmea(valor: float, es_lat: bool) -> tuple:
        hemi = ("N" if valor >= 0 else "S") if es_lat else ("E" if valor >= 0 else "W")
        valor = abs(valor)
        grados = int(valor)
        minutos = (valor - grados) * 60
        texto = f"{grados:02d}{minutos:07.4f}" if es_lat else f"{grados:03d}{minutos:07.4f}"
        return texto, hemi

    @staticmethod
    def _con_checksum(cuerpo: str) -> str:
        return f"${cuerpo}*{calcular_checksum(cuerpo)}"

    def _frase_gga(self, lat, lon, hora) -> str:
        la, ns = self._a_nmea(lat, True)
        lo, ew = self._a_nmea(lon, False)
        sats = 7 + self._azar.randint(0, 3)
        cuerpo = f"GPGGA,{hora:%H%M%S}.00,{la},{ns},{lo},{ew},1,{sats:02d},1.0,2600.0,M,0.0,M,,"
        return self._con_checksum(cuerpo)

    def _frase_rmc(self, lat, lon, hora) -> str:
        la, ns = self._a_nmea(lat, True)
        lo, ew = self._a_nmea(lon, False)
        nudos = self.VELOCIDAD_MS * 3.6 / 1.852
        cuerpo = f"GPRMC,{hora:%H%M%S}.00,A,{la},{ns},{lo},{ew},{nudos:.2f},0.0,{hora:%d%m%y},,,A"
        return self._con_checksum(cuerpo)
