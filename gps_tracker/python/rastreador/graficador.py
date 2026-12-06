"""Clase GraficadorEnVivo: dibuja el recorrido mientras caminamos."""
import math
import time

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from .fuentes import FuenteGPS
from .nmea import ParserNMEA
from .recorrido import Recorrido


class GraficadorEnVivo:
    """Une todo: pide lineas a la fuente, las traduce con el parser,
    las guarda en el recorrido y actualiza la grafica cada 'intervalo_ms'."""

    def __init__(self, fuente: FuenteGPS, recorrido: Recorrido,
                 parser: ParserNMEA = None, intervalo_ms: int = 200):
        self.fuente = fuente
        self.recorrido = recorrido
        self.parser = parser or ParserNMEA()
        self.intervalo_ms = intervalo_ms
        self.terminado = False
        self._satelites = None
        self._crear_figura()

    # ---- dibujo ----------------------------------------------------------
    def _crear_figura(self) -> None:
        self.fig, self.ax = plt.subplots(figsize=(8, 8))
        self.fig.canvas.manager.set_window_title("Rastreador GPS - STM32")
        self.ax.set_title("Por donde he caminado")
        self.ax.set_xlabel("Longitud (grados)")
        self.ax.set_ylabel("Latitud (grados)")
        self.ax.grid(True, alpha=0.3)
        self.ax.ticklabel_format(useOffset=False)
        (self.linea,) = self.ax.plot([], [], "-", color="tab:blue", lw=2, label="Recorrido")
        (self.inicio,) = self.ax.plot([], [], "o", color="tab:green", ms=10, label="Inicio")
        (self.actual,) = self.ax.plot([], [], "o", color="tab:red", ms=10, label="Estoy aqui")
        self.ax.legend(loc="lower right")
        self.texto = self.ax.text(0.02, 0.98, "Esperando senal del GPS...",
                                  transform=self.ax.transAxes, va="top",
                                  bbox=dict(boxstyle="round", fc="white", alpha=0.8))

    def _actualizar(self, _frame):
        self._leer_datos_nuevos()
        if len(self.recorrido) == 0:
            return self.linea, self.inicio, self.actual, self.texto

        xs, ys = self.recorrido.longitudes(), self.recorrido.latitudes()
        self.linea.set_data(xs, ys)
        self.inicio.set_data([xs[0]], [ys[0]])
        self.actual.set_data([xs[-1]], [ys[-1]])
        self._ajustar_zoom(xs, ys)

        p = self.recorrido.ultimo
        estado = "  (fin del archivo)" if self.terminado else ""
        self.texto.set_text(
            f"Puntos: {len(self.recorrido)}\n"
            f"Distancia: {self.recorrido.distancia_total_m:.0f} m\n"
            f"Satelites: {self._satelites if self._satelites is not None else '-'}\n"
            f"Hora UTC: {p.hora}{estado}")
        return self.linea, self.inicio, self.actual, self.texto

    def _ajustar_zoom(self, xs, ys) -> None:
        margen = 0.00015  # ~15 m
        self.ax.set_xlim(min(xs) - margen, max(xs) + margen)
        self.ax.set_ylim(min(ys) - margen, max(ys) + margen)
        # 1 grado de longitud es mas corto que 1 de latitud: corregimos la forma
        self.ax.set_aspect(1 / math.cos(math.radians(ys[-1])), adjustable="box")

    # ---- datos -----------------------------------------------------------
    def _leer_datos_nuevos(self, tiempo_max_s: float = 0.1) -> None:
        """Lee todas las lineas que haya, sin congelar la ventana mas de 0.1 s."""
        if self.terminado:
            return
        fin = time.time() + tiempo_max_s
        while time.time() < fin:
            linea = self.fuente.leer_linea()
            if linea is None:
                self.terminado = True
                return
            if linea == "":
                return
            trama = self.parser.interpretar(linea)
            if trama is None:
                continue
            punto = trama.a_punto()
            if punto is None:
                continue
            if punto.satelites is not None:
                self._satelites = punto.satelites
            self.recorrido.agregar(punto)

    def mostrar(self) -> None:
        """Abre la ventana. Se queda aqui hasta que la cierres."""
        self._anim = FuncAnimation(self.fig, self._actualizar, interval=self.intervalo_ms,
                                   cache_frame_data=False)
        plt.show()
