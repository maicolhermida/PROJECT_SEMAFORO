# ============================================================
#  main.py  -  PROGRAMA PRINCIPAL del rastreador GPS
#
#  Antes de ejecutar, cambia estas 2 lineas:
# ============================================================
SIMULAR = True       # True = GPS de mentiras (sin placa). False = STM32 de verdad
PUERTO = "COM5"      # el puerto de tu placa (miralo en el Administrador de dispositivos)
# ============================================================

from traductor import TraductorNMEA
from fuentes import FuenteSerial, FuenteSimulada
from recorrido import Recorrido
from dibujante import Dibujante


def main():
    # 1) Elegir de donde salen las frases
    if SIMULAR:
        print("Modo SIMULACION (no hace falta la placa)")
        fuente = FuenteSimulada()
    else:
        print("Conectando con la placa en", PUERTO, "...")
        try:
            fuente = FuenteSerial(PUERTO)
        except Exception as error:
            print("No se pudo abrir el puerto:", error)
            print("-> Revisa el numero de COM y cierra cualquier otra consola serie.")
            return

    # 2) Crear los demas objetos
    traductor = TraductorNMEA()
    recorrido = Recorrido()
    dibujante = Dibujante()

    # 3) Repetir mientras la ventana este abierta
    print("Cierra la ventana de la grafica para terminar.")
    while dibujante.ventana_abierta():
        frase = fuente.leer_frase()
        if frase != "":
            print(frase)                         # ver en la consola lo que llega
        punto = traductor.traducir(frase)
        if punto is not None:
            recorrido.agregar(punto)
        dibujante.dibujar(recorrido)

    # 4) Al cerrar: guardar y despedirse
    fuente.cerrar()
    if recorrido.cantidad() > 0:
        recorrido.guardar("recorrido.csv")
        print("Guardado en recorrido.csv")
    print(f"Puntos: {recorrido.cantidad()}  Distancia: {recorrido.distancia():.0f} m  "
          f"Frases danadas: {traductor.frases_con_error}")


main()
