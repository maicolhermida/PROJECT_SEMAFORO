# Rastreador GPS con STM32 + Python (proyecto final de POO)

El STM32 (NUCLEO-H753ZI) lee un GPS NEO-6M y manda sus frases al PC por el cable USB.
Un programa en Python hecho con clases dibuja en vivo por dónde vas caminando.

**👉 Empieza por [`GUIA_COMPLETA.pdf`](GUIA_COMPLETA.pdf)**: todos los pasos en orden, desde instalar
Python hasta ver tu recorrido, y después la explicación del código y las preguntas de la sustentación.

```
 GPS NEO-6M ──9600──► STM32 NUCLEO-H753ZI ──USB (COM virtual, 115200)──► PC: Python
   TX → D0 (PG9)        USART6  →  USART3 (PD8/PD9)                       gráfica en vivo
```

| Carpeta / archivo | Qué es |
|---|---|
| `firmware/pedazos_para_pegar.c` | Los 5 pedazos que se pegan en el `main.c` que genera CubeIDE/CubeMX |
| `firmware/main.c` | Un `main.c` completo, solo para comparar (busca la palabra `PEDAZO`) |
| `python/main.py` | Programa principal (arriba se elige `SIMULAR` y `PUERTO`) |
| `python/punto.py` | Clase `PuntoGPS` |
| `python/traductor.py` | Clase `TraductorNMEA` (texto `$GPGGA` → `PuntoGPS`) |
| `python/fuentes.py` | Clase abstracta `FuenteGPS` → `FuenteSerial` (placa) y `FuenteSimulada` |
| `python/recorrido.py` | Clase `Recorrido` (lista de puntos, distancia, guardar CSV) |
| `python/dibujante.py` | Clase `Dibujante` (ventana de matplotlib) |
| `python/pruebas/probar.py` | Pruebas automáticas |

Uso rápido:

```bash
cd python
pip install pyserial matplotlib
python main.py              # con SIMULAR = True no necesita la placa
python pruebas/probar.py    # pruebas
```

Configuración del `.ioc` (sin "default peripherals"): USART3 Asynchronous 115200 en PD8/PD9,
USART6 Asynchronous 9600 en PG9/PG14 con *USART6 global interrupt*, PB0 como GPIO_Output.

![captura](captura.png)
