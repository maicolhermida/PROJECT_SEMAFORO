# Rastreador GPS con STM32 + Python (proyecto final de POO)

El STM32 lee un módulo GPS y le manda al PC, por el mismo cable USB con el que lo programas,
las frases de posición. Un programa en Python hecho con clases (POO) lee esas frases y dibuja
**en vivo** por dónde vas caminando. Al cerrar la ventana guarda el recorrido en `recorrido.csv`
y en un mapa web `recorrido.html`.

```
 GPS (NEO-6M) ──9600──► STM32 NUCLEO-H753ZI ──USB (ST-LINK, 115200)──► PC: Python + matplotlib
   frases $GPGGA/$GPRMC     USART6 (D0/D1)          USART3 = "COM virtual"         gráfica en vivo
```

Carpetas:

| Carpeta | Qué tiene |
|---|---|
| `firmware/main.c` | El `main.c` del STM32 (lo que escribes va entre `USER CODE BEGIN/END`) |
| `python/` | El programa del PC: `main.py` + el paquete `rastreador/` con las clases |
| `python/datos/ejemplo.nmea` | Un recorrido grabado para probar sin hardware |
| `python/tests/` | Pruebas automáticas (`python -m unittest discover -s tests`) |

---

## 1. Materiales y conexiones

* Placa **NUCLEO-H753ZI** (la misma del proyecto del semáforo).
* Módulo GPS **NEO-6M** (GY-NEO6MV2) u otro que hable NMEA a 9600 baudios.
* 4 cables hembra-hembra / macho-hembra.

| Pin del GPS | Pin de la Nucleo | Para qué |
|---|---|---|
| **TX** | **D0** (PG9 = USART6_RX) | El GPS *habla*, el STM32 *escucha* (se cruzan: TX→RX) |
| RX | D1 (PG14 = USART6_TX) | Opcional (solo si quisieras configurar el GPS) |
| VCC | 3V3 (o 5V si tu módulo dice 5V) | Alimentación |
| GND | GND | Tierra común (¡obligatorio!) |

> El GPS necesita **cielo abierto** (ventana o afuera). La primera vez puede tardar de 30 s a
> 5 minutos en encontrar satélites. Cuando los encuentra, el LED del módulo GPS parpadea.

---

## 2. Lo que hay que hacer en STM32CubeIDE (el ".ioc")

Esto es lo que "toca hacer en el IDE": activar **dos puertos serie (UART)**. Uno para escuchar al
GPS y otro para hablarle al PC. El del PC ya viene listo en la Nucleo: el ST-LINK convierte el
USART3 en un **puerto COM virtual** por el mismo cable USB. Ese COM es el que abre Python.

1. **Crear el proyecto**: `File > New > STM32 Project` → pestaña **Board Selector** → escribe
   `NUCLEO-H753ZI` → `Next` → nombre `GPS_TRACKER`, lenguaje **C** → `Finish`.
   Cuando pregunte *"Initialize all peripherals with their default Mode?"* → **Yes**.
   (Así queda configurado el `COM1` del BSP = USART3 en PD8/PD9 a 115200, y los 3 LEDs.)
2. **Activar el UART del GPS** (pestaña *Pinout & Configuration*):
   * En la vista del chip, haz clic en el pin **PG9** → elige `USART6_RX`.
     Haz clic en **PG14** → elige `USART6_TX`.
   * A la izquierda: `Connectivity > USART6` → **Mode: Asynchronous**.
   * *Parameter Settings*: **Baud Rate = 9600**, Word Length 8 Bits, Parity None, Stop Bits 1.
   * *NVIC Settings*: marca ✅ **USART6 global interrupt** (sin esto, el STM32 no "se entera"
     de que llegan letras).
3. **Reloj**: no hay que tocar nada (64 MHz con el HSI, igual que el semáforo).
4. **Generar el código**: `Ctrl + S` (o `Project > Generate Code`). Di **Yes** si pregunta.
5. **Pegar el código**: abre `Core/Src/main.c` del proyecto nuevo y copia desde
   [`firmware/main.c`](firmware/main.c) **solo lo que está entre `USER CODE BEGIN` y
   `USER CODE END`**: `Includes`, `PD`, `PV`, `PFP`, `WHILE`/`3` y `4`. No copies el archivo
   entero: CubeIDE pudo generar funciones extra (Ethernet, USB…) que tu proyecto sí necesita.
6. **Compilar y cargar**: martillo 🔨 (*Build*) y luego ▶ (*Run*). La placa debe estar
   conectada por el USB del ST-LINK (el conector de arriba, CN1).

### ¿Cómo sé que funciona antes de usar Python?

* LED **verde** parpadea → están llegando frases del GPS.
* LED **amarillo** encendido → el GPS ya tiene satélites (posición válida).
* LED **rojo** encendido → no llega nada del GPS en 3 s: revisa TX→D0 y GND.
* Abre una terminal serie (PuTTY, o en CubeIDE `Window > Show View > Console` →
  *Open Console* → *Command Shell Console* → *Serial Port*) a **115200** en el COM de la placa.
  Deberías ver líneas como `$GPRMC,201530.00,A,0439.5041,N,07405.6220,W,...`.
  **Cierra esa terminal antes de abrir Python** (un puerto COM solo lo puede usar un programa).

¿Qué COM es? En Windows: *Administrador de dispositivos → Puertos (COM y LPT) →
"STMicroelectronics STLink Virtual COM Port (COM5)"*, o ejecuta `python main.py --listar-puertos`.

---

## 3. El programa en Python

```bash
cd gps_tracker/python
pip install -r requirements.txt

python main.py --simular                     # SIN hardware: GPS simulado caminando
python main.py --archivo datos/ejemplo.nmea  # repite un recorrido guardado
python main.py --listar-puertos              # ¿en qué COM está el STM32?
python main.py --puerto COM5                 # CON el STM32 de verdad
```

Al cerrar la ventana se crean `recorrido.csv` (Excel) y `recorrido.html` (ábrelo en el
navegador: tu camino sobre un mapa real).

![captura](captura.png)

### Las clases (lo que vas a explicar en la sustentación)

```mermaid
classDiagram
    class PuntoGPS {
      +latitud: float
      +longitud: float
      +hora: str
      +satelites: int
      +distancia_a(otro) float
    }
    class TramaNMEA {
      <<abstract>>
      -_campos: list
      +es_valida()* bool
      +a_punto()* PuntoGPS
    }
    class TramaGGA
    class TramaRMC
    class ParserNMEA {
      +TIPOS: dict
      +lineas_malas: int
      +interpretar(linea) TramaNMEA
    }
    class FuenteGPS {
      <<abstract>>
      +abrir()*
      +leer_linea()* str
      +cerrar()*
    }
    class FuenteSerial
    class FuenteSimulada
    class FuenteArchivo
    class Recorrido {
      -_puntos: list
      +agregar(punto) bool
      +distancia_total_m: float
      +guardar_csv(ruta)
      +guardar_mapa(ruta)
    }
    class GraficadorEnVivo {
      +mostrar()
    }
    TramaNMEA <|-- TramaGGA
    TramaNMEA <|-- TramaRMC
    FuenteGPS <|-- FuenteSerial
    FuenteGPS <|-- FuenteSimulada
    FuenteGPS <|-- FuenteArchivo
    ParserNMEA ..> TramaNMEA : crea
    TramaNMEA ..> PuntoGPS : crea
    Recorrido o-- PuntoGPS : tiene muchos
    GraficadorEnVivo --> FuenteGPS
    GraficadorEnVivo --> ParserNMEA
    GraficadorEnVivo --> Recorrido
```

| Concepto de POO | Dónde está |
|---|---|
| **Clase y objeto** | `PuntoGPS`, `Recorrido`… cada punto que llega es un objeto |
| **Abstracción** | `FuenteGPS` y `TramaNMEA` son abstractas (`ABC`, `@abstractmethod`): dicen *qué* hacer, no *cómo* |
| **Herencia** | `FuenteSerial`, `FuenteSimulada`, `FuenteArchivo` heredan de `FuenteGPS`; `TramaGGA` y `TramaRMC` de `TramaNMEA` |
| **Polimorfismo** | `GraficadorEnVivo` llama `fuente.leer_linea()` sin saber si es el STM32, un archivo o la simulación; `trama.a_punto()` funciona distinto en GGA y RMC |
| **Encapsulamiento** | atributos privados `_puntos`, `_campos`, `_serial`; `Recorrido.puntos` devuelve una copia |
| **Composición** | un `Recorrido` *tiene* muchos `PuntoGPS`; el `GraficadorEnVivo` *tiene* una fuente, un parser y un recorrido |
| **Extensible** | para leer otra frase (p. ej. `$GPVTG`) basta crear `TramaVTG(TramaNMEA)` y anotarla en `ParserNMEA.TIPOS` |

---

## 4. Problemas comunes

| Síntoma | Solución |
|---|---|
| `could not open port 'COM5': PermissionError` | La terminal de CubeIDE/PuTTY tiene el puerto abierto: ciérrala |
| La ventana dice *"Esperando señal del GPS..."* para siempre | El GPS no tiene satélites: sal a cielo abierto y espera (LED amarillo de la Nucleo) |
| No llega nada (LED rojo) | TX del GPS debe ir a **D0**; GND común; baudios del USART6 = 9600 |
| Llegan letras raras | Baudios mal: USART6 a 9600 (GPS) y Python a 115200 (PC) |
| El camino "tiembla" estando quieto | Normal: el GPS tiene ±3 m de error. `Recorrido(distancia_minima_m=3)` lo suaviza |
