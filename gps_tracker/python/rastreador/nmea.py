"""Lectura de frases NMEA (el "idioma" que hablan los GPS).

Ejemplo de frase:
    $GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A

Aqui se ve HERENCIA y POLIMORFISMO:
    TramaNMEA (clase abstracta, la "mama")
      |-- TramaGGA  (posicion + satelites + altitud)
      |-- TramaRMC  (posicion + velocidad + si es valida)
Las dos saben responder a .a_punto(), cada una a su manera.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Type

from .punto import PuntoGPS


def calcular_checksum(cuerpo: str) -> str:
    """XOR de todas las letras entre '$' y '*', en hexadecimal (2 cifras)."""
    resultado = 0
    for letra in cuerpo:
        resultado ^= ord(letra)
    return f"{resultado:02X}"


def grados_decimales(valor: str, hemisferio: str) -> Optional[float]:
    """Convierte '4807.038','N' (grados y minutos) en 48.1173 (grados decimales)."""
    if not valor or not hemisferio:
        return None
    numero = float(valor)
    grados = int(numero // 100)
    minutos = numero - grados * 100
    decimal = grados + minutos / 60
    return -decimal if hemisferio in ("S", "W") else decimal


def formatear_hora(hhmmss: str) -> str:
    if len(hhmmss) < 6:
        return ""
    return f"{hhmmss[0:2]}:{hhmmss[2:4]}:{hhmmss[4:6]}"


class TramaNMEA(ABC):
    """Clase base (abstracta) de toda frase NMEA."""

    TIPO = ""  # cada hija dice su tipo: "GGA", "RMC"...

    def __init__(self, campos: List[str]):
        self._campos = campos  # encapsulado: los de afuera usan los metodos

    def campo(self, i: int) -> str:
        return self._campos[i] if i < len(self._campos) else ""

    @abstractmethod
    def es_valida(self) -> bool:
        """True si el GPS ya tiene senal de satelites."""

    @abstractmethod
    def a_punto(self) -> Optional[PuntoGPS]:
        """Convierte la frase en un PuntoGPS (o None si no hay posicion)."""


class TramaGGA(TramaNMEA):
    """$GPGGA: hora, lat, lon, calidad del fix, satelites, altitud."""

    TIPO = "GGA"

    def es_valida(self) -> bool:
        return self.campo(6) not in ("", "0")

    def a_punto(self) -> Optional[PuntoGPS]:
        lat = grados_decimales(self.campo(2), self.campo(3))
        lon = grados_decimales(self.campo(4), self.campo(5))
        if not self.es_valida() or lat is None or lon is None:
            return None
        sats = int(self.campo(7)) if self.campo(7) else None
        alt = float(self.campo(9)) if self.campo(9) else None
        return PuntoGPS(lat, lon, formatear_hora(self.campo(1)), satelites=sats, altitud=alt)


class TramaRMC(TramaNMEA):
    """$GPRMC: hora, A/V (valida o no), lat, lon, velocidad en nudos."""

    TIPO = "RMC"
    NUDOS_A_KMH = 1.852

    def es_valida(self) -> bool:
        return self.campo(2) == "A"

    def a_punto(self) -> Optional[PuntoGPS]:
        lat = grados_decimales(self.campo(3), self.campo(4))
        lon = grados_decimales(self.campo(5), self.campo(6))
        if not self.es_valida() or lat is None or lon is None:
            return None
        vel = float(self.campo(7)) * self.NUDOS_A_KMH if self.campo(7) else None
        return PuntoGPS(lat, lon, formatear_hora(self.campo(1)), velocidad_kmh=vel)


class ParserNMEA:
    """Recibe una linea de texto y devuelve la Trama correcta (o None).

    Para agregar otro tipo de frase solo hay que crear otra clase hija
    y anotarla en TIPOS. El resto del programa no cambia.
    """

    TIPOS: Dict[str, Type[TramaNMEA]] = {"GGA": TramaGGA, "RMC": TramaRMC}

    def __init__(self, verificar_checksum: bool = True):
        self.verificar_checksum = verificar_checksum
        self.lineas_malas = 0  # contador para saber si hay ruido en el cable

    def interpretar(self, linea: str) -> Optional[TramaNMEA]:
        linea = linea.strip()
        if not linea.startswith("$"):
            return None  # comentarios del STM32 ("# ...") u otra basura
        cuerpo, _, checksum = linea[1:].partition("*")
        if self.verificar_checksum and checksum:
            if calcular_checksum(cuerpo) != checksum[:2].upper():
                self.lineas_malas += 1
                return None
        campos = cuerpo.split(",")
        tipo = campos[0][-3:]  # "GPGGA" -> "GGA", "GNRMC" -> "RMC"
        clase = self.TIPOS.get(tipo)
        return clase(campos) if clase else None

    def a_punto(self, linea: str) -> Optional[PuntoGPS]:
        """Atajo: de una linea de texto directo a PuntoGPS."""
        trama = self.interpretar(linea)
        return trama.a_punto() if trama else None
