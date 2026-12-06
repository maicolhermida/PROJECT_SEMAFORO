"""Rastreador GPS: lee un STM32 + GPS por el puerto serie y dibuja el recorrido."""
from .punto import PuntoGPS
from .nmea import ParserNMEA, TramaNMEA, TramaGGA, TramaRMC
from .fuentes import FuenteGPS, FuenteSerial, FuenteSimulada, FuenteArchivo
from .recorrido import Recorrido
from .graficador import GraficadorEnVivo

__all__ = [
    "PuntoGPS", "ParserNMEA", "TramaNMEA", "TramaGGA", "TramaRMC",
    "FuenteGPS", "FuenteSerial", "FuenteSimulada", "FuenteArchivo",
    "Recorrido", "GraficadorEnVivo",
]
