# ============================================================
#  dibujante.py  -  Clase Dibujante
#  Dibuja el recorrido en una ventana y la va actualizando.
# ============================================================
import matplotlib.pyplot as plt


class Dibujante:

    def __init__(self):
        plt.ion()                                    # modo "en vivo"
        self.figura, self.ejes = plt.subplots(figsize=(8, 8))
        self.ejes.set_title("Por donde he caminado")
        self.ejes.set_xlabel("Longitud")
        self.ejes.set_ylabel("Latitud")
        self.ejes.grid(True)
        self.ejes.ticklabel_format(useOffset=False)
        self.linea, = self.ejes.plot([], [], "b-", linewidth=2, label="Recorrido")
        self.inicio, = self.ejes.plot([], [], "go", markersize=10, label="Inicio")
        self.yo, = self.ejes.plot([], [], "ro", markersize=10, label="Estoy aqui")
        self.ejes.legend(loc="lower right")
        self.texto = self.ejes.text(0.02, 0.98, "Esperando senal del GPS...",
                                    transform=self.ejes.transAxes, va="top",
                                    bbox=dict(facecolor="white"))
        self._puntos_dibujados = 0          # para redibujar solo cuando hay algo nuevo
        plt.show(block=False)

    def ventana_abierta(self):
        return plt.fignum_exists(self.figura.number)

    def dibujar(self, recorrido):
        if recorrido.cantidad() > 0 and recorrido.cantidad() != self._puntos_dibujados:
            self._puntos_dibujados = recorrido.cantidad()
            x = recorrido.longitudes()
            y = recorrido.latitudes()
            self.linea.set_data(x, y)
            self.inicio.set_data([x[0]], [y[0]])
            self.yo.set_data([x[-1]], [y[-1]])

            margen = 0.0002    # unos 20 metros alrededor del camino
            self.ejes.set_xlim(min(x) - margen, max(x) + margen)
            self.ejes.set_ylim(min(y) - margen, max(y) + margen)
            self.ejes.set_aspect("equal", adjustable="box")

            p = recorrido.ultimo()
            self.texto.set_text(f"Puntos: {recorrido.cantidad()}\n"
                                f"Distancia: {recorrido.distancia():.0f} m\n"
                                f"Satelites: {p.satelites}\n"
                                f"Hora (UTC): {p.hora}")
            self.figura.canvas.draw_idle()       # redibujar (solo si hubo un punto nuevo)
        self.figura.canvas.flush_events()        # mantener viva la ventana (sin parpadeo)
