# ============================================================
#  traductor.py  -  Clase TraductorNMEA
#  El GPS habla "NMEA": frases de texto separadas por comas, asi:
#
#  $GPGGA,201530.00,0439.5041,N,07405.6220,W,1,08,1.0,2600.0,M,0.0,M,,*76
#    0       1          2     3     4      5 6  7 ...
#    tipo   hora     latitud N/S longitud E/W | satelites
#                                            1 = hay senal, 0 = no hay
#
#  Esta clase convierte esa frase en un objeto PuntoGPS.
# ============================================================
from punto import PuntoGPS


class TraductorNMEA:

    def __init__(self):
        self.frases_con_error = 0   # cuenta las frases que llegaron danadas

    def traducir(self, frase):
        """Recibe una frase de texto. Devuelve un PuntoGPS, o None si la
        frase no sirve (no es GGA, esta danada o el GPS aun no tiene senal)."""
        frase = frase.strip()

        # 1) Solo nos interesan las frases GGA ($GPGGA o $GNGGA)
        if not frase.startswith("$") or frase[3:6] != "GGA":
            return None

        # 2) Revisar que no llego danada (el numero despues del '*')
        if "*" in frase:
            contenido, codigo = frase[1:].split("*", 1)
            if self.calcular_codigo(contenido) != codigo[:2].upper():
                self.frases_con_error += 1
                return None
        else:
            contenido = frase[1:]

        # 3) Partir la frase en pedazos por las comas
        partes = contenido.split(",")
        if len(partes) < 8:
            return None
        if partes[6] == "0" or partes[2] == "":
            return None   # el GPS todavia no tiene satelites

        # 4) Convertir cada pedazo
        latitud = self.a_grados(partes[2], partes[3])
        longitud = self.a_grados(partes[4], partes[5])
        hora = partes[1][0:2] + ":" + partes[1][2:4] + ":" + partes[1][4:6]
        satelites = int(partes[7]) if partes[7] else 0
        return PuntoGPS(latitud, longitud, hora, satelites)

    def a_grados(self, texto, letra):
        """El GPS manda '0439.5041' = 04 grados y 39.5041 minutos.
        Lo pasamos a grados normales: 4 + 39.5041/60 = 4.6584
        Si es Sur (S) u Oeste (W) el numero es negativo."""
        numero = float(texto)
        grados = int(numero // 100)
        minutos = numero - grados * 100
        resultado = grados + minutos / 60
        if letra == "S" or letra == "W":
            resultado = -resultado
        return resultado

    def calcular_codigo(self, contenido):
        """Codigo de control (checksum): se hace XOR con todas las letras.
        Si da igual al que mando el GPS, la frase llego bien."""
        codigo = 0
        for letra in contenido:
            codigo = codigo ^ ord(letra)
        return format(codigo, "02X")
