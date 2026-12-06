"""Pruebas: python -m unittest discover -s tests   (desde la carpeta python/)"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rastreador import (FuenteSimulada, ParserNMEA, PuntoGPS, Recorrido,  # noqa: E402
                        TramaGGA, TramaRMC)

GGA = "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47"
RMC = "$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A"


class TestParser(unittest.TestCase):
    def setUp(self):
        self.parser = ParserNMEA()

    def test_gga(self):
        trama = self.parser.interpretar(GGA)
        self.assertIsInstance(trama, TramaGGA)
        p = trama.a_punto()
        self.assertAlmostEqual(p.latitud, 48.1173, places=4)
        self.assertAlmostEqual(p.longitud, 11.516667, places=5)
        self.assertEqual(p.satelites, 8)
        self.assertEqual(p.hora, "12:35:19")

    def test_rmc(self):
        trama = self.parser.interpretar(RMC)
        self.assertIsInstance(trama, TramaRMC)
        self.assertAlmostEqual(trama.a_punto().velocidad_kmh, 22.4 * 1.852, places=3)

    def test_checksum_malo(self):
        self.assertIsNone(self.parser.interpretar(GGA[:-2] + "00"))
        self.assertEqual(self.parser.lineas_malas, 1)

    def test_sin_senal(self):
        sin_fix = "$GPRMC,123519,V,,,,,,,230394,,,N"
        self.assertIsNone(self.parser.a_punto(sin_fix))

    def test_sur_oeste_negativos(self):
        linea = "$GPGGA,000000,0439.504,S,07405.622,W,1,05,1.0,0,M,0,M,,"
        p = ParserNMEA(verificar_checksum=False).a_punto(linea)
        self.assertLess(p.latitud, 0)
        self.assertLess(p.longitud, 0)

    def test_ignora_basura(self):
        self.assertIsNone(self.parser.interpretar("# Rastreador GPS listo"))
        self.assertIsNone(self.parser.interpretar("$GPGSV,1,1,00*79"))


class TestRecorrido(unittest.TestCase):
    def test_distancia(self):
        r = Recorrido()
        r.agregar(PuntoGPS(0.0, 0.0))
        r.agregar(PuntoGPS(0.0, 0.001))   # ~111 m al este en el ecuador
        self.assertAlmostEqual(r.distancia_total_m, 111.2, delta=0.5)

    def test_ignora_temblor(self):
        r = Recorrido(distancia_minima_m=2)
        r.agregar(PuntoGPS(0.0, 0.0))
        self.assertFalse(r.agregar(PuntoGPS(0.0, 0.000001)))
        self.assertEqual(len(r), 1)


class TestSimulacion(unittest.TestCase):
    def test_simulador_genera_frases_validas(self):
        parser, r = ParserNMEA(), Recorrido()
        with FuenteSimulada(pausa_s=0, max_puntos=50) as f:
            while (linea := f.leer_linea()) is not None:
                punto = parser.a_punto(linea)
                if punto:
                    r.agregar(punto)
        self.assertEqual(parser.lineas_malas, 0)
        self.assertGreater(len(r), 30)
        # caminando ~1.4 m por segundo, 50 segundos -> entre 40 y 80 m
        self.assertTrue(40 < r.distancia_total_m < 80, r.distancia_total_m)


if __name__ == "__main__":
    unittest.main()
