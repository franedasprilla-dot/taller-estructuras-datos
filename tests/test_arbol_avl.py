"""Pruebas del árbol AVL (índice por identificador).

Cubre los casos del enunciado:
  - Prueba de indexación: buscar elementos aleatorios y confirmar que la
    búsqueda es eficiente (O(log n)).
  - Prueba de equilibrio: insertar una secuencia desbalanceada y verificar
    que el árbol se reestructura.
"""

import math
import random
import time
import unittest

from estructuras import ArbolAVL, ClaveDuplicadaError


def altura_maxima_avl(n: int) -> float:
    """Cota teórica de la altura de un AVL con n nodos: ~1.44·log2(n+2) − 0.328."""
    return 1.4405 * math.log2(n + 2) - 0.3277


class PruebaOperacionesBasicas(unittest.TestCase):
    def test_insertar_y_buscar(self):
        arbol = ArbolAVL()
        for clave in [50, 20, 70, 10, 30, 60, 80]:
            arbol.insertar(clave, f"tarea {clave}")
        self.assertEqual(arbol.buscar(30), "tarea 30")
        self.assertEqual(arbol.buscar(80), "tarea 80")
        self.assertIsNone(arbol.buscar(99))
        self.assertIn(60, arbol)
        self.assertNotIn(65, arbol)
        self.assertEqual(len(arbol), 7)

    def test_clave_duplicada_no_modifica_el_arbol(self):
        arbol = ArbolAVL()
        arbol.insertar(1, "a")
        with self.assertRaises(ClaveDuplicadaError):
            arbol.insertar(1, "b")
        self.assertEqual(arbol.buscar(1), "a")
        self.assertEqual(len(arbol), 1)
        self.assertTrue(arbol.es_valido())

    def test_inorden_devuelve_las_claves_ordenadas(self):
        claves = random.Random(5).sample(range(10_000), 400)
        arbol = ArbolAVL()
        for c in claves:
            arbol.insertar(c, None)
        self.assertEqual(arbol.claves(), sorted(claves))
        self.assertEqual(arbol.minimo(), min(claves))
        self.assertEqual(arbol.maximo(), max(claves))

    def test_eliminar_con_reequilibrio(self):
        azar = random.Random(11)
        claves = azar.sample(range(100_000), 2000)
        arbol = ArbolAVL()
        for c in claves:
            arbol.insertar(c, c * 2)
        azar.shuffle(claves)
        for i, c in enumerate(claves[:1500]):
            self.assertEqual(arbol.eliminar(c), c * 2)
            self.assertNotIn(c, arbol)
            if i % 50 == 0:  # revisar todo el árbol cada cierto tiempo
                self.assertTrue(arbol.es_valido())
        self.assertTrue(arbol.es_valido())
        self.assertEqual(arbol.claves(), sorted(claves[1500:]))

    def test_eliminar_inexistente_lanza_error(self):
        arbol = ArbolAVL()
        arbol.insertar(5, None)
        with self.assertRaises(KeyError):
            arbol.eliminar(6)
        self.assertEqual(len(arbol), 1)


class PruebaIndexacion(unittest.TestCase):
    """Buscar elementos aleatorios y confirmar tiempos de respuesta eficientes."""

    @classmethod
    def setUpClass(cls):
        azar = random.Random(2024)
        cls.n = 50_000
        cls.claves = azar.sample(range(10_000_000), cls.n)
        cls.arbol = ArbolAVL()
        for c in cls.claves:
            cls.arbol.insertar(c, f"tarea {c}")
        cls.consultas = [azar.choice(cls.claves) for _ in range(2000)]

    def test_todas_las_busquedas_aleatorias_encuentran_su_elemento(self):
        for c in self.consultas:
            self.assertEqual(self.arbol.buscar(c), f"tarea {c}")

    def test_comparaciones_logaritmicas(self):
        altura = self.arbol.altura()
        self.assertLessEqual(altura, altura_maxima_avl(self.n))  # ~22 para 50 000 nodos
        for c in self.consultas:
            _, camino = self.arbol.buscar_con_camino(c)
            self.assertLessEqual(len(camino), altura)
        promedio = sum(len(self.arbol.buscar_con_camino(c)[1]) for c in self.consultas) / len(self.consultas)
        # En promedio se necesitan alrededor de log2(n) comparaciones (~15.6), no n/2 (25 000)
        self.assertLess(promedio, math.log2(self.n) + 2)

    def test_mucho_mas_rapido_que_una_busqueda_lineal(self):
        lista = list(self.claves)
        consultas = self.consultas[:300]

        inicio = time.perf_counter()
        for c in consultas:
            self.arbol.buscar(c)
        tiempo_avl = time.perf_counter() - inicio

        inicio = time.perf_counter()
        for c in consultas:
            for elemento in lista:  # recorrido elemento por elemento
                if elemento == c:
                    break
        tiempo_lineal = time.perf_counter() - inicio

        self.assertLess(tiempo_avl * 20, tiempo_lineal,
                        f"AVL: {tiempo_avl:.4f}s, lineal: {tiempo_lineal:.4f}s")


class PruebaEquilibrio(unittest.TestCase):
    """Insertar secuencias desbalanceadas y verificar que el árbol se reestructura."""

    def test_caso_RR_secuencia_creciente(self):
        arbol = ArbolAVL()
        for c in [10, 20, 30]:
            arbol.insertar(c, None)
        self.assertEqual(arbol.raiz.clave, 20)
        self.assertEqual([r.caso for r in arbol.ultimas_rotaciones], ["RR"])
        self.assertEqual(arbol.altura(), 2)

    def test_caso_LL_secuencia_decreciente(self):
        arbol = ArbolAVL()
        for c in [30, 20, 10]:
            arbol.insertar(c, None)
        self.assertEqual(arbol.raiz.clave, 20)
        self.assertEqual([r.caso for r in arbol.ultimas_rotaciones], ["LL"])

    def test_caso_LR(self):
        arbol = ArbolAVL()
        for c in [30, 10, 20]:
            arbol.insertar(c, None)
        self.assertEqual(arbol.raiz.clave, 20)
        self.assertEqual([r.caso for r in arbol.ultimas_rotaciones], ["LR"])

    def test_caso_RL(self):
        arbol = ArbolAVL()
        for c in [10, 30, 20]:
            arbol.insertar(c, None)
        self.assertEqual(arbol.raiz.clave, 20)
        self.assertEqual([r.caso for r in arbol.ultimas_rotaciones], ["RL"])

    def test_secuencia_ordenada_queda_perfectamente_equilibrada(self):
        # En un árbol binario de búsqueda común, insertar 1, 2, 3, ..., 1023
        # produce una "lista" de altura 1023. El AVL debe quedar con altura 10.
        arbol = ArbolAVL()
        for c in range(1, 1024):
            arbol.insertar(c, None)
            self.assertLessEqual(arbol.altura(), altura_maxima_avl(c))
        self.assertTrue(arbol.es_valido())
        self.assertEqual(arbol.altura(), 10)  # log2(1024) = 10
        self.assertGreater(sum(arbol.conteo_rotaciones.values()), 0)

    def test_secuencia_decreciente_y_zigzag(self):
        for secuencia in (list(range(2000, 0, -1)),
                          [x for par in zip(range(1, 1001), range(2000, 1000, -1)) for x in par]):
            arbol = ArbolAVL()
            for c in secuencia:
                arbol.insertar(c, None)
            self.assertTrue(arbol.es_valido())
            self.assertLessEqual(arbol.altura(), altura_maxima_avl(len(secuencia)))

    def test_eliminar_provoca_rotacion(self):
        #        20                       30
        #       /  \     eliminar 10     /  \
        #     10    30   ----------->   20    40
        #             \
        #              40
        arbol = ArbolAVL()
        for c in [20, 10, 30, 40]:
            arbol.insertar(c, None)
        arbol.eliminar(10)
        self.assertEqual(arbol.raiz.clave, 30)
        self.assertEqual([r.caso for r in arbol.ultimas_rotaciones], ["RR"])
        self.assertTrue(arbol.es_valido())


if __name__ == "__main__":
    unittest.main()
