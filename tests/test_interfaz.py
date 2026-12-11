"""Prueba rápida de que la interfaz se construye y responde a las acciones.

Se omite automáticamente si Tkinter no está instalado o no hay pantalla
(por ejemplo, en un servidor sin entorno gráfico).
"""

import unittest

try:
    import tkinter as tk
except ImportError:  # pragma: no cover
    tk = None


@unittest.skipIf(tk is None, "Tkinter no está instalado")
class PruebaInterfaz(unittest.TestCase):
    def setUp(self):
        try:
            self.raiz = tk.Tk()
        except tk.TclError:
            self.skipTest("No hay pantalla disponible")
        self.raiz.withdraw()  # no mostrar la ventana durante la prueba
        from gui.app import AplicacionTareas

        self.app = AplicacionTareas(self.raiz)

    def tearDown(self):
        self.raiz.destroy()

    def test_flujo_completo(self):
        app = self.app
        app.cargar_ejemplo()
        self.assertEqual(len(app.lista.get_children()), 3)
        self.assertIn("101", app.lbl_siguiente.cget("text"))

        app.var_id.set("200")
        app.var_descripcion.set("Tarea desde la interfaz")
        app.var_prioridad.set("Alta")
        app.var_fecha.set("2020-01-01")
        app.agregar()
        self.assertIsNotNone(app.gestor.buscar_tarea(200))
        self.assertIn("200", app.lbl_siguiente.cget("text"))  # vencida y alta: va primero

        app.var_buscar.set("102")
        app.buscar()
        self.assertTrue(app.busqueda_encontrada)
        self.assertEqual(app.camino_busqueda[-1], 102)

        app.var_cantidad.set("20")
        app.var_consecutivos.set(True)
        app.generar()
        self.assertEqual(len(app.gestor), 24)

        app.completar_mas_prioritaria()
        self.assertEqual(len(app.gestor), 23)
        self.assertEqual(app.gestor.completadas[0].id, 200)
        self.assertEqual(len(app.lista_completadas.get_children()), 1)
        self.assertTrue(app.gestor.es_consistente())
        self.raiz.update_idletasks()


if __name__ == "__main__":
    unittest.main()
