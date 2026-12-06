# Pruebas automaticas. Ejecutar desde la carpeta python:  python pruebas/probar.py
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from punto import PuntoGPS            # noqa: E402
from traductor import TraductorNMEA   # noqa: E402
from fuentes import FuenteSimulada    # noqa: E402
from recorrido import Recorrido       # noqa: E402

FRASE = "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47"


class Pruebas(unittest.TestCase):
    def test_traduce_frase_real(self):
        p = TraductorNMEA().traducir(FRASE)
        self.assertAlmostEqual(p.latitud, 48.1173, places=4)
        self.assertAlmostEqual(p.longitud, 11.516667, places=5)
        self.assertEqual(p.satelites, 8)
        self.assertEqual(p.hora, "12:35:19")

    def test_frase_danada(self):
        t = TraductorNMEA()
        self.assertIsNone(t.traducir(FRASE[:-2] + "00"))
        self.assertEqual(t.frases_con_error, 1)

    def test_sin_senal_y_basura(self):
        t = TraductorNMEA()
        self.assertIsNone(t.traducir("$GPGGA,123519,,,,,0,00,,,M,,M,,"))
        self.assertIsNone(t.traducir("Rastreador GPS listo"))
        self.assertIsNone(t.traducir("$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A"))
        self.assertIsNone(t.traducir(""))

    def test_sur_y_oeste_negativos(self):
        p = TraductorNMEA().traducir("$GPGGA,000000,0439.504,S,07405.622,W,1,05,1.0,0,M,0,M,,")
        self.assertLess(p.latitud, 0)
        self.assertLess(p.longitud, 0)

    def test_distancia(self):
        self.assertAlmostEqual(PuntoGPS(0, 0).distancia_a(PuntoGPS(0, 0.001)), 111.2, delta=0.5)

    def test_simulador(self):
        f, t, r = FuenteSimulada(), TraductorNMEA(), Recorrido()
        f_sleep = __import__("time").sleep
        __import__("time").sleep = lambda s: None      # no esperar en la prueba
        try:
            for _ in range(30):
                r.agregar(t.traducir(f.leer_frase()))
        finally:
            __import__("time").sleep = f_sleep
        self.assertGreater(r.cantidad(), 20)
        self.assertTrue(30 < r.distancia() < 55, r.distancia())


unittest.main()
