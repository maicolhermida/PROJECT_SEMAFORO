"""Rastreador GPS con STM32 - programa principal.

Ejemplos:
    python main.py --simular                    # sin hardware (GPS inventado)
    python main.py --listar-puertos             # ver en que COM esta el STM32
    python main.py --puerto COM3                # con el STM32 de verdad (Windows)
    python main.py --puerto /dev/ttyACM0        # con el STM32 de verdad (Linux)
    python main.py --archivo datos/ejemplo.nmea # repetir un recorrido guardado

Al cerrar la ventana se guardan recorrido.csv y recorrido.html (mapa).
"""
import argparse
import sys

from rastreador import (FuenteArchivo, FuenteSerial, FuenteSimulada,
                        GraficadorEnVivo, ParserNMEA, Recorrido)


def crear_fuente(args):
    """Elige la fuente segun lo que escribiste en la consola (polimorfismo)."""
    if args.simular:
        return FuenteSimulada()
    if args.archivo:
        return FuenteArchivo(args.archivo)
    if args.puerto:
        return FuenteSerial(args.puerto, args.baudios)
    return None


def main() -> int:
    p = argparse.ArgumentParser(description="Dibuja en vivo el recorrido del GPS del STM32")
    p.add_argument("--puerto", help="puerto serie del STM32, ej. COM3 o /dev/ttyACM0")
    p.add_argument("--baudios", type=int, default=115200)
    p.add_argument("--simular", action="store_true", help="usar un GPS simulado (sin hardware)")
    p.add_argument("--archivo", help="archivo .nmea para repetir un recorrido")
    p.add_argument("--listar-puertos", action="store_true", help="mostrar los puertos y salir")
    p.add_argument("--csv", default="recorrido.csv", help="donde guardar los puntos")
    p.add_argument("--mapa", default="recorrido.html", help="donde guardar el mapa web")
    args = p.parse_args()

    if args.listar_puertos:
        for linea in FuenteSerial.listar_puertos() or ["(no se encontro ningun puerto)"]:
            print(linea)
        return 0

    fuente = crear_fuente(args)
    if fuente is None:
        p.print_help()
        print("\nUsa --simular, --archivo o --puerto.")
        return 1

    recorrido = Recorrido()
    parser = ParserNMEA()
    try:
        with fuente:
            GraficadorEnVivo(fuente, recorrido, parser).mostrar()
    except Exception as error:  # p. ej. puerto ocupado o mal escrito
        print(f"Error: {error}")
        print("Consejo: cierra la consola serie de STM32CubeIDE/PuTTY y revisa el COM con --listar-puertos")
        return 1

    print(f"Puntos: {len(recorrido)}  |  Distancia: {recorrido.distancia_total_m:.0f} m"
          f"  |  Frases con error: {parser.lineas_malas}")
    if len(recorrido):
        recorrido.guardar_csv(args.csv)
        print(f"Guardado: {args.csv}")
        try:
            recorrido.guardar_mapa(args.mapa)
            print(f"Guardado: {args.mapa}  (abrelo con el navegador)")
        except ImportError:
            print("Para el mapa web instala folium:  pip install folium")
    return 0


if __name__ == "__main__":
    sys.exit(main())
