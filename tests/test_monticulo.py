"""Pruebas del montículo binario máximo (cola de prioridad).

Cubre los casos del enunciado:
  - Prueba de inserción: insertar tareas con distintas prioridades y verificar
    el orden de extracción.
  - Prueba de eliminación: extraer elementos y comprobar que la estructura
    del montículo se mantiene después de cada operación.
"""

import random
import unittest

from estructuras import MonticuloMaximo, MonticuloVacioError


def nuevo_monticulo():
    # Elementos de prueba: tuplas (id, prioridad)
    return MonticuloMaximo(prioridad=lambda e: e[1], identificador=lambda e: e[0])


class PruebaInsercion(unittest.TestCase):
    def test_orden_de_extraccion_con_prioridades_distintas(self):
        m = nuevo_monticulo()
        for elemento in [(1, 5), (2, 9), (3, 1), (4, 7), (5, 3), (6, 8), (7, 2)]:
            m.insertar(elemento)
            self.assertTrue(m.es_valido())
        extraidos = [m.extraer_maximo()[1] for _ in range(len(m))]
        self.assertEqual(extraidos, [9, 8, 7, 5, 3, 2, 1])

    def test_el_maximo_siempre_esta_en_la_raiz(self):
        m = nuevo_monticulo()
        mayor = -1
        for i, prioridad in enumerate(random.Random(1).sample(range(10_000), 500)):
            m.insertar((i, prioridad))
            mayor = max(mayor, prioridad)
            self.assertEqual(m.ver_maximo()[1], mayor)

    def test_muchas_inserciones_aleatorias_salen_ordenadas(self):
        azar = random.Random(42)
        elementos = [(i, azar.randint(0, 100)) for i in range(2000)]
        m = nuevo_monticulo()
        for e in elementos:
            m.insertar(e)
        self.assertTrue(m.es_valido())
        prioridades = [m.extraer_maximo()[1] for _ in range(len(elementos))]
        self.assertEqual(prioridades, sorted((p for _, p in elementos), reverse=True))

    def test_no_permite_identificadores_repetidos(self):
        m = nuevo_monticulo()
        m.insertar((1, 5))
        with self.assertRaises(ValueError):
            m.insertar((1, 9))
        self.assertEqual(len(m), 1)


class PruebaEliminacion(unittest.TestCase):
    def test_la_estructura_se_mantiene_tras_cada_extraccion(self):
        azar = random.Random(7)
        m = nuevo_monticulo()
        for i in range(300):
            m.insertar((i, azar.randint(0, 50)))
        anterior = float("inf")
        while not m.esta_vacio():
            _, prioridad = m.extraer_maximo()
            self.assertLessEqual(prioridad, anterior)  # nunca sale algo más prioritario después
            self.assertTrue(m.es_valido())
            anterior = prioridad

    def test_eliminar_un_elemento_cualquiera_por_identificador(self):
        azar = random.Random(3)
        m = nuevo_monticulo()
        restantes = {}
        for i in range(200):
            p = azar.randint(0, 1000)
            m.insertar((i, p))
            restantes[i] = p
        for ident in azar.sample(list(restantes), 120):
            eliminado = m.eliminar(ident)
            self.assertEqual(eliminado, (ident, restantes.pop(ident)))
            self.assertNotIn(ident, m)
            self.assertTrue(m.es_valido())
        self.assertEqual(len(m), len(restantes))
        self.assertEqual(m.ver_maximo()[1], max(restantes.values()))

    def test_extraer_de_vacio_lanza_error(self):
        m = nuevo_monticulo()
        with self.assertRaises(MonticuloVacioError):
            m.extraer_maximo()
        with self.assertRaises(MonticuloVacioError):
            m.ver_maximo()

    def test_eliminar_inexistente_lanza_error(self):
        m = nuevo_monticulo()
        m.insertar((1, 1))
        with self.assertRaises(KeyError):
            m.eliminar(99)


class PruebaActualizacion(unittest.TestCase):
    def test_subir_y_bajar_prioridad_reubica_el_elemento(self):
        # Elementos mutables para poder cambiarles la prioridad
        datos = {i: [i, p] for i, p in enumerate([10, 20, 30, 40, 50])}
        m = MonticuloMaximo(prioridad=lambda e: e[1], identificador=lambda e: e[0])
        for e in datos.values():
            m.insertar(e)

        datos[0][1] = 100  # el menos prioritario pasa a ser el más prioritario
        m.actualizar(0)
        self.assertTrue(m.es_valido())
        self.assertEqual(m.ver_maximo()[0], 0)

        datos[0][1] = -1  # y ahora pasa a ser el último
        m.actualizar(0)
        self.assertTrue(m.es_valido())
        orden = [m.extraer_maximo()[0] for _ in range(len(m))]
        self.assertEqual(orden, [4, 3, 2, 1, 0])

    def test_elementos_por_prioridad_no_modifica_el_monticulo(self):
        m = nuevo_monticulo()
        for i, p in enumerate([3, 1, 4, 1, 5, 9, 2, 6]):
            m.insertar((i, p))
        copia_arreglo = m.como_lista()
        listado = [p for _, p in m.elementos_por_prioridad()]
        self.assertEqual(listado, [9, 6, 5, 4, 3, 2, 1, 1])
        self.assertEqual(m.como_lista(), copia_arreglo)
        self.assertEqual(len(m), 8)


if __name__ == "__main__":
    unittest.main()
