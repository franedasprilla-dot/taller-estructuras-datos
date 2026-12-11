"""Pruebas del gestor de tareas (montículo + AVL trabajando juntos)."""

import random
import unittest
from datetime import date, timedelta

from modelo import GestorTareas, Prioridad, TareaDuplicadaError, TareaNoEncontradaError
from modelo.datos_ejemplo import cargar_ejemplo_enunciado, generar_tareas

HOY = date(2026, 12, 4)


class PruebaEjemploDelEnunciado(unittest.TestCase):
    def setUp(self):
        self.gestor = GestorTareas()
        self.gestor.agregar_tarea(101, "Estudiar para el examen", "Alta", HOY + timedelta(days=3))
        self.gestor.agregar_tarea(102, "Comprar útiles escolares", "Media", HOY + timedelta(days=3))
        self.gestor.agregar_tarea(103, "Revisar correos electrónicos", "Baja", HOY + timedelta(days=3))

    def test_la_primera_de_la_cola_es_la_de_prioridad_alta(self):
        self.assertEqual(self.gestor.ver_mas_prioritaria().id, 101)
        self.assertEqual([t.id for t in self.gestor.tareas_por_prioridad()], [101, 102, 103])

    def test_buscar_por_id_en_el_avl(self):
        tarea = self.gestor.buscar_tarea(102)
        self.assertEqual(tarea.descripcion, "Comprar útiles escolares")
        self.assertEqual(tarea.prioridad, Prioridad.MEDIA)
        self.assertIsNone(self.gestor.buscar_tarea(999))

    def test_completar_quita_la_tarea_del_heap_y_del_avl(self):
        completada = self.gestor.completar_mas_prioritaria()
        self.assertEqual(completada.id, 101)
        self.assertIsNone(self.gestor.buscar_tarea(101))  # ya no está en el AVL
        self.assertNotIn(101, self.gestor.monticulo)       # ni en el montículo
        self.assertEqual(self.gestor.ver_mas_prioritaria().id, 102)
        self.assertEqual(len(self.gestor), 2)
        self.assertEqual([t.id for t in self.gestor.completadas], [101])
        self.assertTrue(self.gestor.es_consistente())

    def test_completar_una_tarea_que_no_es_la_primera(self):
        self.gestor.completar_tarea(102)
        self.assertEqual([t.id for t in self.gestor.tareas_por_prioridad()], [101, 103])
        self.assertTrue(self.gestor.es_consistente())


class PruebaReglasDelGestor(unittest.TestCase):
    def test_id_repetido_se_rechaza(self):
        gestor = GestorTareas()
        gestor.agregar_tarea(1, "A", "Alta", HOY)
        with self.assertRaises(TareaDuplicadaError):
            gestor.agregar_tarea(1, "B", "Baja", HOY)
        self.assertEqual(len(gestor), 1)
        self.assertEqual(len(gestor.monticulo), 1)

    def test_datos_invalidos_se_rechazan(self):
        gestor = GestorTareas()
        with self.assertRaises(ValueError):
            gestor.agregar_tarea("abc", "Tarea", "Alta", HOY)
        with self.assertRaises(ValueError):
            gestor.agregar_tarea(1, "   ", "Alta", HOY)
        with self.assertRaises(ValueError):
            gestor.agregar_tarea(1, "Tarea", "Urgentísima", HOY)
        with self.assertRaises(ValueError):
            gestor.agregar_tarea(1, "Tarea", "Alta", "31/02/2026")
        self.assertEqual(len(gestor), 0)

    def test_acepta_textos_desde_la_interfaz(self):
        gestor = GestorTareas()
        tarea = gestor.agregar_tarea(" 7 ", "Tarea", "media", "25/12/2026", "Hogar")
        self.assertEqual(tarea.id, 7)
        self.assertEqual(tarea.prioridad, Prioridad.MEDIA)
        self.assertEqual(tarea.fecha_vencimiento, date(2026, 12, 25))

    def test_desempate_por_fecha_y_por_orden_de_llegada(self):
        gestor = GestorTareas()
        gestor.agregar_tarea(1, "Alta que vence tarde", "Alta", HOY + timedelta(days=10))
        gestor.agregar_tarea(2, "Alta que vence pronto", "Alta", HOY + timedelta(days=1))
        gestor.agregar_tarea(3, "Alta, misma fecha que la 2, llegó después", "Alta", HOY + timedelta(days=1))
        gestor.agregar_tarea(4, "Media que vence ya", "Media", HOY)
        self.assertEqual([t.id for t in gestor.tareas_por_prioridad()], [2, 3, 1, 4])

    def test_actualizar_prioridad_reordena_la_cola(self):
        gestor = GestorTareas()
        gestor.agregar_tarea(1, "A", "Alta", HOY)
        gestor.agregar_tarea(2, "B", "Media", HOY)
        gestor.agregar_tarea(3, "C", "Baja", HOY)
        gestor.actualizar_tarea(3, prioridad="Alta", fecha_vencimiento=HOY - timedelta(days=1))
        self.assertEqual(gestor.ver_mas_prioritaria().id, 3)
        gestor.actualizar_tarea(3, prioridad=Prioridad.BAJA)
        self.assertEqual([t.id for t in gestor.tareas_por_prioridad()], [1, 2, 3])
        self.assertTrue(gestor.es_consistente())

    def test_actualizar_con_datos_invalidos_no_cambia_nada(self):
        gestor = GestorTareas()
        gestor.agregar_tarea(1, "A", "Alta", HOY)
        with self.assertRaises(ValueError):
            gestor.actualizar_tarea(1, prioridad="Media", fecha_vencimiento="no es fecha")
        tarea = gestor.buscar_tarea(1)
        self.assertEqual((tarea.prioridad, tarea.fecha_vencimiento), (Prioridad.ALTA, HOY))

    def test_operaciones_sobre_ids_inexistentes(self):
        gestor = GestorTareas()
        with self.assertRaises(TareaNoEncontradaError):
            gestor.completar_tarea(5)
        with self.assertRaises(TareaNoEncontradaError):
            gestor.eliminar_tarea(5)
        with self.assertRaises(TareaNoEncontradaError):
            gestor.actualizar_tarea(5, descripcion="x")
        self.assertIsNone(gestor.completar_mas_prioritaria())
        self.assertIsNone(gestor.ver_mas_prioritaria())

    def test_cargar_ejemplo_dos_veces_no_duplica(self):
        gestor = GestorTareas()
        self.assertEqual(len(cargar_ejemplo_enunciado(gestor, HOY)), 3)
        self.assertEqual(len(cargar_ejemplo_enunciado(gestor, HOY)), 0)
        self.assertEqual(gestor.ver_mas_prioritaria().id, 101)


class PruebaConsistencia(unittest.TestCase):
    def test_operaciones_aleatorias_mantienen_ambas_estructuras_sincronizadas(self):
        """1500 operaciones al azar comparadas contra un diccionario de referencia."""
        azar = random.Random(99)
        gestor = GestorTareas()
        referencia = {}
        for paso in range(1500):
            operacion = azar.random()
            if operacion < 0.5 or not referencia:
                id_tarea = azar.randint(1, 3000)
                if id_tarea in referencia:
                    with self.assertRaises(TareaDuplicadaError):
                        gestor.agregar_tarea(id_tarea, "x", "Baja", HOY)
                else:
                    referencia[id_tarea] = gestor.agregar_tarea(
                        id_tarea, f"Tarea {id_tarea}", azar.choice(list(Prioridad)),
                        HOY + timedelta(days=azar.randint(0, 20)))
            elif operacion < 0.7:
                esperada = max(referencia.values(), key=lambda t: t.clave_prioridad())
                self.assertIs(gestor.completar_mas_prioritaria(), esperada)
                del referencia[esperada.id]
            elif operacion < 0.85:
                id_tarea = azar.choice(list(referencia))
                gestor.completar_tarea(id_tarea)
                del referencia[id_tarea]
            else:
                id_tarea = azar.choice(list(referencia))
                gestor.actualizar_tarea(id_tarea, prioridad=azar.choice(list(Prioridad)))

            if paso % 100 == 0:
                self.assertTrue(gestor.es_consistente())
        self.assertTrue(gestor.es_consistente())
        self.assertEqual([t.id for t in gestor.tareas_por_id()], sorted(referencia))

    def test_generador_con_ids_consecutivos(self):
        gestor = GestorTareas()
        tareas = generar_tareas(gestor, 200, ids_consecutivos=True, semilla=1, hoy=HOY)
        self.assertEqual([t.id for t in tareas], list(range(101, 301)))
        self.assertTrue(gestor.es_consistente())
        self.assertLessEqual(gestor.arbol.altura(), 9)  # la altura mínima posible para 200 nodos es 8


if __name__ == "__main__":
    unittest.main()
