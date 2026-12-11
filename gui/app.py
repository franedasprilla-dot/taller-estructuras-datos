"""Interfaz gráfica (Tkinter) del gestor de tareas.

La interfaz no implementa ninguna estructura de datos: solo llama al
GestorTareas y dibuja el estado del montículo y del árbol AVL.
"""

from __future__ import annotations

import math
import random
import time
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import font as tkfont
from tkinter import messagebox, ttk
from typing import List, Optional

from estructuras import factor_equilibrio
from modelo import GestorTareas, Prioridad, Tarea
from modelo.datos_ejemplo import CATEGORIAS, cargar_ejemplo_enunciado, generar_tareas

from .lienzo_arbol import LienzoArbol

COLORES = {
    Prioridad.ALTA: {"fondo": "#fde2e1", "borde": "#c0392b"},
    Prioridad.MEDIA: {"fondo": "#fdf0c4", "borde": "#c98b00"},
    Prioridad.BAJA: {"fondo": "#d9f2e1", "borde": "#2e8b57"},
}
COLOR_CAMINO = "#2563eb"
COLOR_ENCONTRADO = "#16a34a"
COLOR_SUAVE = "#6b7280"
ETIQUETAS_PRIORIDAD = [p.etiqueta for p in sorted(Prioridad, reverse=True)]  # Alta, Media, Baja


def calcular_escala(raiz: tk.Tk) -> float:
    """Factor de escala para pantallas de alta resolución (1.0 = 96 ppp)."""
    try:
        return max(1.0, min(raiz.winfo_fpixels("1i") / 96.0, 3.0))
    except tk.TclError:
        return 1.0


def _fuente_derivada(base: tkfont.Font, aumento: int, peso: str = "normal") -> tkfont.Font:
    fuente = base.copy()
    tamano = int(base.cget("size"))
    if tamano < 0:  # tamaño en píxeles
        fuente.configure(size=tamano - round(aumento * 1.33), weight=peso)
    else:  # tamaño en puntos
        fuente.configure(size=tamano + aumento, weight=peso)
    return fuente


def texto_dias(tarea: Tarea) -> str:
    dias = tarea.dias_restantes()
    if dias < 0:
        return f"vencida hace {-dias} d"
    if dias == 0:
        return "vence hoy"
    if dias == 1:
        return "mañana"
    return f"en {dias} días"


class AplicacionTareas:
    def __init__(self, raiz: tk.Tk, gestor: Optional[GestorTareas] = None) -> None:
        self.raiz = raiz
        self.gestor = gestor or GestorTareas()
        self.escala = calcular_escala(raiz)

        # Estado de la última búsqueda en el AVL (para resaltar el camino)
        self.camino_busqueda: List[int] = []
        self.busqueda_encontrada = False
        self.texto_rotaciones = "Todavía no hay rotaciones."

        self._configurar_estilos()
        self._construir_ventana()
        self.refrescar()
        self.registrar("Listo. Agregue tareas o pulse «Cargar ejemplo del enunciado».")

    # ==================================================================
    # Construcción de la interfaz
    # ==================================================================
    def _px(self, valor: float) -> int:
        return round(valor * self.escala)

    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self.raiz)
        if estilo.theme_use() == "default" and "clam" in estilo.theme_names():
            estilo.theme_use("clam")  # en Linux el tema "default" se ve anticuado

        base = tkfont.nametofont("TkDefaultFont")
        self.fuente_titulo = _fuente_derivada(base, 7, "bold")
        self.fuente_negrita = _fuente_derivada(base, 0, "bold")
        self.fuente_siguiente = _fuente_derivada(base, 1, "bold")

        estilo.configure("Titulo.TLabel", font=self.fuente_titulo)
        estilo.configure("Suave.TLabel", foreground=COLOR_SUAVE)
        estilo.configure("Siguiente.TLabel", font=self.fuente_siguiente)
        estilo.configure("Negrita.TLabel", font=self.fuente_negrita)
        estilo.configure("Treeview", rowheight=base.metrics("linespace") + self._px(8))
        estilo.configure("Treeview.Heading", font=self.fuente_negrita)

        # Arreglo de un error de Tk 8.6.9 que ignora los colores de fila del Treeview
        def sin_entradas_por_defecto(opcion: str):
            return [e for e in estilo.map("Treeview", query_opt=opcion) if e[:2] != ("!disabled", "!selected")]

        estilo.map("Treeview",
                   foreground=sin_entradas_por_defecto("foreground"),
                   background=sin_entradas_por_defecto("background"))

    def _construir_ventana(self) -> None:
        r = self.raiz
        r.title("Gestor de Tareas · Montículo + Árbol AVL")
        ancho = min(self._px(1320), int(r.winfo_screenwidth() * 0.94))
        alto = min(self._px(820), int(r.winfo_screenheight() * 0.88))
        r.geometry(f"{ancho}x{alto}")
        r.minsize(min(self._px(980), ancho), min(self._px(600), alto))

        encabezado = ttk.Frame(r, padding=(self._px(14), self._px(10), self._px(14), self._px(2)))
        encabezado.pack(fill="x")
        ttk.Label(encabezado, text="Gestor de Tareas", style="Titulo.TLabel").pack(side="left")
        ttk.Label(encabezado, text="   cola de prioridad con montículo binario  ·  índice con árbol AVL",
                  style="Suave.TLabel").pack(side="left", pady=(self._px(6), 0))
        self.var_resumen = tk.StringVar()
        ttk.Label(encabezado, textvariable=self.var_resumen, style="Negrita.TLabel").pack(
            side="right", pady=(self._px(6), 0))

        cuerpo = ttk.PanedWindow(r, orient="horizontal")
        cuerpo.pack(fill="both", expand=True, padx=self._px(10), pady=(self._px(6), self._px(10)))

        lateral = ttk.Frame(cuerpo, padding=(0, 0, self._px(8), 0))
        cuerpo.add(lateral, weight=0)
        self._construir_formulario(lateral)
        self._construir_busqueda(lateral)
        self._construir_datos_prueba(lateral)

        derecha = ttk.PanedWindow(cuerpo, orient="vertical")
        cuerpo.add(derecha, weight=1)

        superior = ttk.Frame(derecha)
        derecha.add(superior, weight=4)
        self._construir_siguiente(superior)
        self.pestanas = ttk.Notebook(superior)
        self.pestanas.pack(fill="both", expand=True)
        self._construir_pestana_lista()
        self._construir_pestana_monticulo()
        self._construir_pestana_avl()
        self._construir_pestana_completadas()

        marco_registro = ttk.LabelFrame(derecha, text="Registro de operaciones", padding=self._px(6))
        derecha.add(marco_registro, weight=1)
        self.registro = tk.Text(marco_registro, height=4, wrap="word", relief="flat",
                                background="#f6f7f9", foreground="#1f2937", font="TkDefaultFont",
                                padx=self._px(6), pady=self._px(4), state="disabled")
        barra = ttk.Scrollbar(marco_registro, command=self.registro.yview)
        self.registro.configure(yscrollcommand=barra.set)
        self.registro.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.registro.tag_configure("hora", foreground="#9ca3af")
        self.registro.tag_configure("avl", foreground=COLOR_CAMINO)
        self.registro.tag_configure("error", foreground="#b91c1c")

    # ---------------- panel lateral ----------------
    def _construir_formulario(self, padre: ttk.Frame) -> None:
        marco = ttk.LabelFrame(padre, text="Tarea", padding=self._px(10))
        marco.pack(fill="x", pady=(0, self._px(8)))
        marco.columnconfigure(1, weight=1)

        self.var_id = tk.StringVar(value=str(self.gestor.siguiente_id()))
        self.var_descripcion = tk.StringVar()
        self.var_prioridad = tk.StringVar(value="Media")
        self.var_fecha = tk.StringVar(value=(date.today() + timedelta(days=7)).isoformat())
        self.var_categoria = tk.StringVar(value="Universidad")

        pad = {"pady": self._px(3)}
        ttk.Label(marco, text="ID").grid(row=0, column=0, sticky="w", **pad)
        ttk.Entry(marco, textvariable=self.var_id, width=10).grid(row=0, column=1, sticky="w", **pad)

        ttk.Label(marco, text="Descripción").grid(row=1, column=0, sticky="w", padx=(0, self._px(8)), **pad)
        entrada_desc = ttk.Entry(marco, textvariable=self.var_descripcion, width=30)
        entrada_desc.grid(row=1, column=1, sticky="ew", **pad)
        entrada_desc.bind("<Return>", lambda _e: self.agregar())
        self.entrada_descripcion = entrada_desc

        ttk.Label(marco, text="Prioridad").grid(row=2, column=0, sticky="w", **pad)
        ttk.Combobox(marco, textvariable=self.var_prioridad, values=ETIQUETAS_PRIORIDAD,
                     state="readonly", width=12).grid(row=2, column=1, sticky="w", **pad)

        ttk.Label(marco, text="Vence").grid(row=3, column=0, sticky="w", **pad)
        fila_fecha = ttk.Frame(marco)
        fila_fecha.grid(row=3, column=1, sticky="ew", **pad)
        ttk.Entry(fila_fecha, textvariable=self.var_fecha, width=12).pack(side="left")
        ttk.Label(fila_fecha, text="  AAAA-MM-DD", style="Suave.TLabel").pack(side="left")

        ttk.Label(marco, text="Categoría").grid(row=4, column=0, sticky="w", **pad)
        ttk.Combobox(marco, textvariable=self.var_categoria, values=CATEGORIAS, width=18).grid(
            row=4, column=1, sticky="w", **pad)

        botones = ttk.Frame(marco)
        botones.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(self._px(8), 0))
        for col in range(3):
            botones.columnconfigure(col, weight=1)
        ttk.Button(botones, text="Agregar", command=self.agregar).grid(row=0, column=0, sticky="ew")
        ttk.Button(botones, text="Guardar cambios", command=self.guardar_cambios).grid(
            row=0, column=1, sticky="ew", padx=self._px(4))
        ttk.Button(botones, text="Limpiar", command=self.limpiar_formulario).grid(row=0, column=2, sticky="ew")

    def _construir_busqueda(self, padre: ttk.Frame) -> None:
        marco = ttk.LabelFrame(padre, text="Buscar por ID  (árbol AVL)", padding=self._px(10))
        marco.pack(fill="x", pady=(0, self._px(8)))
        fila = ttk.Frame(marco)
        fila.pack(fill="x")
        self.var_buscar = tk.StringVar()
        entrada = ttk.Entry(fila, textvariable=self.var_buscar, width=12)
        entrada.pack(side="left")
        entrada.bind("<Return>", lambda _e: self.buscar())
        ttk.Button(fila, text="Buscar", command=self.buscar).pack(side="left", padx=(self._px(6), 0))
        self.lbl_busqueda = ttk.Label(marco, text="Escriba un ID y pulse Buscar.", style="Suave.TLabel",
                                      justify="left")
        self.lbl_busqueda.pack(fill="x", pady=(self._px(6), 0))
        self._ajustar_al_ancho(self.lbl_busqueda)

    def _construir_datos_prueba(self, padre: ttk.Frame) -> None:
        marco = ttk.LabelFrame(padre, text="Datos de prueba", padding=self._px(10))
        marco.pack(fill="x")
        fila1 = ttk.Frame(marco)
        fila1.pack(fill="x")
        fila1.columnconfigure(0, weight=1)
        ttk.Button(fila1, text="Cargar ejemplo del enunciado", command=self.cargar_ejemplo).grid(
            row=0, column=0, sticky="ew")
        ttk.Button(fila1, text="Vaciar todo", command=self.vaciar).grid(
            row=0, column=1, sticky="ew", padx=(self._px(4), 0))
        fila2 = ttk.Frame(marco)
        fila2.pack(fill="x", pady=(self._px(8), 0))
        ttk.Label(fila2, text="Generar").pack(side="left")
        self.var_cantidad = tk.StringVar(value="15")
        ttk.Spinbox(fila2, from_=1, to=1000, textvariable=self.var_cantidad, width=6).pack(
            side="left", padx=self._px(4))
        ttk.Label(fila2, text="tareas al azar").pack(side="left")
        ttk.Button(fila2, text="Generar", command=self.generar).pack(side="right")
        self.var_consecutivos = tk.BooleanVar(value=False)
        ttk.Checkbutton(marco, text="con IDs consecutivos (secuencia desbalanceada)",
                        variable=self.var_consecutivos).pack(anchor="w", pady=(self._px(4), 0))

    def _construir_siguiente(self, padre: ttk.Frame) -> None:
        marco = ttk.LabelFrame(padre, text="Siguiente en la cola  (raíz del montículo)",
                               padding=(self._px(10), self._px(6)))
        marco.pack(fill="x", pady=(0, self._px(6)))
        ttk.Button(marco, text="Completar la más prioritaria",
                   command=self.completar_mas_prioritaria).pack(side="right", padx=(self._px(10), 0))
        textos = ttk.Frame(marco)
        textos.pack(side="left", fill="x", expand=True)
        self.lbl_siguiente = ttk.Label(textos, text="—", style="Siguiente.TLabel")
        self.lbl_siguiente.pack(fill="x")
        self.lbl_siguiente_detalle = ttk.Label(textos, text="", style="Suave.TLabel")
        self.lbl_siguiente_detalle.pack(fill="x")

    # ---------------- pestañas ----------------
    def _construir_pestana_lista(self) -> None:
        marco = ttk.Frame(self.pestanas, padding=self._px(8))
        self.pestanas.add(marco, text="  Lista de tareas  ")

        barra = ttk.Frame(marco)
        barra.pack(fill="x", pady=(0, self._px(6)))
        ttk.Label(barra, text="Ordenar por:").pack(side="left")
        self.var_orden = tk.StringVar(value="prioridad")
        ttk.Radiobutton(barra, text="Prioridad (montículo)", value="prioridad",
                        variable=self.var_orden, command=self.refrescar_lista).pack(side="left", padx=self._px(8))
        ttk.Radiobutton(barra, text="ID (inorden del AVL)", value="id",
                        variable=self.var_orden, command=self.refrescar_lista).pack(side="left")
        ttk.Button(barra, text="Eliminar seleccionada", command=self.eliminar_seleccionada).pack(side="right")
        ttk.Button(barra, text="Completar seleccionada", command=self.completar_seleccionada).pack(
            side="right", padx=self._px(4))

        contenedor = ttk.Frame(marco)
        contenedor.pack(fill="both", expand=True)
        columnas = {
            "pos": ("#", 40, "center"),
            "id": ("ID", 60, "center"),
            "descripcion": ("Descripción", 230, "w"),
            "prioridad": ("Prioridad", 80, "center"),
            "vence": ("Vence", 95, "center"),
            "dias": ("Plazo", 110, "center"),
            "categoria": ("Categoría", 100, "w"),
        }
        self.lista = ttk.Treeview(contenedor, columns=list(columnas), show="headings", selectmode="browse")
        for clave, (titulo, ancho, alineacion) in columnas.items():
            self.lista.heading(clave, text=titulo)
            self.lista.column(clave, width=self._px(ancho), anchor=alineacion,
                              stretch=(clave == "descripcion"))
        for prioridad in Prioridad:
            self.lista.tag_configure(prioridad.name, background=COLORES[prioridad]["fondo"])
        self.lista.tag_configure("vencida", foreground="#b91c1c")
        barra_y = ttk.Scrollbar(contenedor, orient="vertical", command=self.lista.yview)
        self.lista.configure(yscrollcommand=barra_y.set)
        self.lista.pack(side="left", fill="both", expand=True)
        barra_y.pack(side="right", fill="y")
        self.lista.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self.lista.bind("<Delete>", lambda _e: self.eliminar_seleccionada())

    def _construir_pestana_monticulo(self) -> None:
        marco = ttk.Frame(self.pestanas, padding=self._px(8))
        self.pestanas.add(marco, text="  Montículo (heap)  ")
        self._explicacion(
            marco,
            "Montículo máximo guardado en un arreglo: cada nodo tiene prioridad mayor o igual que "
            "sus hijos, por eso la raíz [0] es siempre la tarea más urgente. Los hijos de la "
            "posición i están en 2i+1 y 2i+2. Desempate: vence antes → llegó antes.",
        )
        # Lo de abajo se empaca primero para que el lienzo no lo empuje fuera de la ventana
        self.txt_arreglo = tk.Text(marco, height=2, wrap="word", relief="flat", background="#f6f7f9",
                                   font="TkFixedFont", padx=self._px(6), pady=self._px(4), state="disabled")
        self.txt_arreglo.pack(side="bottom", fill="x")
        ttk.Label(marco, text="Arreglo interno (posición: ID·prioridad)", style="Negrita.TLabel").pack(
            side="bottom", anchor="w", pady=(self._px(6), self._px(2)))
        self.lienzo_heap = LienzoArbol(marco, self.escala)
        self.lienzo_heap.pack(fill="both", expand=True)

    def _construir_pestana_avl(self) -> None:
        marco = ttk.Frame(self.pestanas, padding=self._px(8))
        self.pestanas.add(marco, text="  Árbol AVL  ")
        self.pestana_avl = marco

        barra = ttk.Frame(marco)
        barra.pack(fill="x", pady=(0, self._px(4)))
        self.lbl_info_avl = ttk.Label(barra, text="", style="Negrita.TLabel")
        self.lbl_info_avl.pack(side="left")
        ttk.Button(barra, text="Medir 1000 búsquedas", command=self.medir_busquedas).pack(side="right")
        self._explicacion(
            marco,
            "Cada nodo es una tarea indexada por su ID. Debajo: h = altura del nodo y "
            "fe = factor de equilibrio (altura izquierda − altura derecha), que en un AVL siempre "
            "es −1, 0 o 1. En azul, el camino recorrido por la última búsqueda.",
        )
        self.lbl_rotaciones = ttk.Label(marco, text="", justify="left")
        self.lbl_rotaciones.pack(side="bottom", fill="x", pady=(self._px(6), 0))
        self._ajustar_al_ancho(self.lbl_rotaciones)
        self.lienzo_avl = LienzoArbol(marco, self.escala)
        self.lienzo_avl.pack(fill="both", expand=True)

    def _construir_pestana_completadas(self) -> None:
        marco = ttk.Frame(self.pestanas, padding=self._px(8))
        self.pestanas.add(marco, text="  Completadas  ")
        self.pestana_completadas = marco
        columnas = {
            "n": ("Orden", 60, "center"),
            "id": ("ID", 60, "center"),
            "descripcion": ("Descripción", 280, "w"),
            "prioridad": ("Prioridad", 80, "center"),
            "vence": ("Vence", 95, "center"),
            "categoria": ("Categoría", 100, "w"),
        }
        self.lista_completadas = ttk.Treeview(marco, columns=list(columnas), show="headings")
        for clave, (titulo, ancho, alineacion) in columnas.items():
            self.lista_completadas.heading(clave, text=titulo)
            self.lista_completadas.column(clave, width=self._px(ancho), anchor=alineacion,
                                          stretch=(clave == "descripcion"))
        self.lista_completadas.pack(fill="both", expand=True)

    def _explicacion(self, padre: ttk.Frame, texto: str) -> None:
        etiqueta = ttk.Label(padre, text=texto, style="Suave.TLabel", justify="left")
        etiqueta.pack(fill="x", pady=(0, self._px(6)))
        self._ajustar_al_ancho(etiqueta)

    @staticmethod
    def _ajustar_al_ancho(etiqueta: ttk.Label) -> None:
        """Hace que el texto de la etiqueta se parta según el ancho disponible."""
        etiqueta.bind("<Configure>", lambda e: e.widget.configure(wraplength=max(e.width - 4, 50)))

    # ==================================================================
    # Refresco de la vista
    # ==================================================================
    def refrescar(self) -> None:
        self.refrescar_lista()
        self.refrescar_siguiente()
        self.dibujar_monticulo()
        self.dibujar_avl()
        self.refrescar_completadas()
        self.var_resumen.set(
            f"Pendientes: {len(self.gestor)}     Altura AVL: {self.gestor.arbol.altura()}     "
            f"Completadas: {len(self.gestor.completadas)}"
        )

    def refrescar_lista(self) -> None:
        seleccion = self.lista.selection()
        self.lista.delete(*self.lista.get_children())
        por_prioridad = self.var_orden.get() == "prioridad"
        tareas = self.gestor.tareas_por_prioridad() if por_prioridad else self.gestor.tareas_por_id()
        for posicion, tarea in enumerate(tareas, start=1):
            etiquetas = [tarea.prioridad.name]
            if tarea.esta_vencida():
                etiquetas.append("vencida")
            self.lista.insert("", "end", iid=str(tarea.id), tags=etiquetas, values=(
                posicion if por_prioridad else "",
                tarea.id,
                tarea.descripcion,
                tarea.prioridad.etiqueta,
                tarea.fecha_vencimiento.isoformat(),
                texto_dias(tarea),
                tarea.categoria,
            ))
        existentes = [iid for iid in seleccion if self.lista.exists(iid)]
        if existentes:
            self.lista.selection_set(existentes)

    def refrescar_siguiente(self) -> None:
        tarea = self.gestor.ver_mas_prioritaria()
        if tarea is None:
            self.lbl_siguiente.configure(text="No hay tareas pendientes.")
            self.lbl_siguiente_detalle.configure(text="")
            return
        self.lbl_siguiente.configure(text=f"{tarea.id} · {tarea.descripcion}")
        self.lbl_siguiente_detalle.configure(
            text=f"Prioridad {tarea.prioridad.etiqueta} · vence {tarea.fecha_vencimiento.isoformat()} "
                 f"({texto_dias(tarea)}) · {tarea.categoria}")

    def refrescar_completadas(self) -> None:
        self.lista_completadas.delete(*self.lista_completadas.get_children())
        for n, tarea in enumerate(self.gestor.completadas, start=1):
            self.lista_completadas.insert("", "end", values=(
                n, tarea.id, tarea.descripcion, tarea.prioridad.etiqueta,
                tarea.fecha_vencimiento.isoformat(), tarea.categoria))

    def dibujar_monticulo(self) -> None:
        datos = self.gestor.monticulo.como_lista()
        n = len(datos)

        def hijos(i: int):
            izq, der = 2 * i + 1, 2 * i + 2
            return (izq if izq < n else None, der if der < n else None)

        def estilo(i: int):
            colores = COLORES[datos[i].prioridad]
            return colores["fondo"], colores["borde"], 3.5 if i == 0 else 1.5

        self.lienzo_heap.dibujar(
            raiz=0 if n else None,
            hijos=hijos,
            etiqueta=lambda i: str(datos[i].id),
            detalle=lambda i: f"[{i}] {datos[i].prioridad.etiqueta}",
            estilo=estilo,
            mensaje_vacio="El montículo está vacío.",
        )
        texto = "   ".join(f"[{i}] {t.id}·{t.prioridad.etiqueta[0]}" for i, t in enumerate(datos)) or "[ ]"
        self._poner_texto(self.txt_arreglo, texto)

    def dibujar_avl(self) -> None:
        arbol = self.gestor.arbol
        en_camino = set(self.camino_busqueda)
        encontrado = self.camino_busqueda[-1] if (self.busqueda_encontrada and self.camino_busqueda) else None

        def estilo(nodo):
            colores = COLORES[nodo.valor.prioridad]
            if nodo.clave == encontrado:
                return colores["fondo"], COLOR_ENCONTRADO, 4
            if nodo.clave in en_camino:
                return colores["fondo"], COLOR_CAMINO, 3
            return colores["fondo"], colores["borde"], 1.5

        def detalle(nodo):
            fe = factor_equilibrio(nodo)
            return f"h={nodo.altura}  fe={fe:+d}" if fe else f"h={nodo.altura}  fe=0"

        self.lienzo_avl.dibujar(
            raiz=arbol.raiz,
            hijos=lambda nodo: (nodo.izquierdo, nodo.derecho),
            etiqueta=lambda nodo: str(nodo.clave),
            detalle=detalle,
            estilo=estilo,
            mensaje_vacio="El árbol AVL está vacío.",
            resaltar_arista=lambda padre, hijo: padre.clave in en_camino and hijo.clave in en_camino,
        )

        n, h = len(arbol), arbol.altura()
        if n:
            cota = 1.44 * math.log2(n + 2) - 0.328
            self.lbl_info_avl.configure(
                text=f"{n} nodos · altura {h} · mínima posible {math.ceil(math.log2(n + 1))} · "
                     f"máxima para un AVL ≈ {cota:.1f}")
        else:
            self.lbl_info_avl.configure(text="0 nodos")
        c = arbol.conteo_rotaciones
        self.lbl_rotaciones.configure(
            text=f"Última operación: {self.texto_rotaciones}\n"
                 f"Rotaciones acumuladas: LL {c['LL']} · RR {c['RR']} · LR {c['LR']} · RL {c['RL']}")

    # ==================================================================
    # Acciones
    # ==================================================================
    def agregar(self) -> None:
        try:
            tarea = self.gestor.agregar_tarea(
                self.var_id.get(), self.var_descripcion.get(), self.var_prioridad.get(),
                self.var_fecha.get(), self.var_categoria.get())
        except (ValueError, LookupError) as error:
            self._error("No se pudo agregar la tarea", error)
            return
        posicion = self.gestor.monticulo.posicion_de(tarea.id)
        self.registrar(f"Agregada {tarea.id} «{tarea.descripcion}» ({tarea.prioridad.etiqueta}): "
                       f"quedó en la posición [{posicion}] del montículo y se indexó en el AVL.")
        self._despues_de_modificar()
        self.var_descripcion.set("")
        self.var_id.set(str(self.gestor.siguiente_id()))
        self._seleccionar(tarea.id)
        self.entrada_descripcion.focus_set()

    def guardar_cambios(self) -> None:
        try:
            id_tarea = int(self.var_id.get().strip())
        except ValueError:
            self._error("No se pudo actualizar", "Escriba el ID (número) de la tarea a modificar.")
            return
        if id_tarea not in self.gestor:
            self._error("No se pudo actualizar", f"No existe una tarea con ID {id_tarea}.")
            return
        antes = self.gestor.monticulo.posicion_de(id_tarea)
        try:
            tarea = self.gestor.actualizar_tarea(
                id_tarea, descripcion=self.var_descripcion.get(), prioridad=self.var_prioridad.get(),
                fecha_vencimiento=self.var_fecha.get(), categoria=self.var_categoria.get())
        except (ValueError, LookupError) as error:
            self._error("No se pudo actualizar", error)
            return
        despues = self.gestor.monticulo.posicion_de(id_tarea)
        movimiento = "no cambió de lugar" if antes == despues else f"pasó de [{antes}] a [{despues}]"
        self.registrar(f"Actualizada {tarea.id}: en el montículo {movimiento}.")
        self._limpiar_busqueda()
        self.refrescar()
        self._seleccionar(tarea.id)

    def limpiar_formulario(self) -> None:
        self.lista.selection_remove(*self.lista.selection())
        self.var_id.set(str(self.gestor.siguiente_id()))
        self.var_descripcion.set("")
        self.var_prioridad.set("Media")
        self.var_fecha.set((date.today() + timedelta(days=7)).isoformat())
        self.var_categoria.set("Universidad")

    def buscar(self) -> None:
        texto = self.var_buscar.get().strip()
        try:
            id_tarea = int(texto)
        except ValueError:
            self.lbl_busqueda.configure(text="Escriba un ID numérico.")
            return
        inicio = time.perf_counter()
        tarea, camino = self.gestor.buscar_con_camino(id_tarea)
        microsegundos = (time.perf_counter() - inicio) * 1e6

        self.camino_busqueda = camino
        self.busqueda_encontrada = tarea is not None
        recorrido = " → ".join(str(c) for c in camino) or "(árbol vacío)"
        comparaciones = f"{len(camino)} " + ("comparación" if len(camino) == 1 else "comparaciones")
        if tarea is not None:
            self.lbl_busqueda.configure(
                style="TLabel",
                text=f"Encontrada: {tarea.descripcion} ({tarea.prioridad.etiqueta})\n"
                     f"{comparaciones} · altura del árbol {self.gestor.arbol.altura()} · "
                     f"{microsegundos:.1f} µs\nCamino: {recorrido}")
            self.registrar(f"Búsqueda de {id_tarea} en el AVL: encontrada con {comparaciones} "
                           f"({recorrido}).", "avl")
            self._seleccionar(tarea.id)
        else:
            self.lbl_busqueda.configure(
                style="TLabel",
                text=f"No existe una tarea con ID {id_tarea}.\n{comparaciones} · camino: {recorrido}")
            self.registrar(f"Búsqueda de {id_tarea} en el AVL: no existe ({comparaciones}).", "avl")
        self.dibujar_avl()
        self.pestanas.select(self.pestana_avl)

    def completar_mas_prioritaria(self) -> None:
        tarea = self.gestor.completar_mas_prioritaria()
        if tarea is None:
            messagebox.showinfo("Cola vacía", "No hay tareas pendientes.", parent=self.raiz)
            return
        self.registrar(f"Completada {tarea.id} «{tarea.descripcion}»: se extrajo de la raíz del "
                       f"montículo y se eliminó del AVL.")
        self._despues_de_modificar()

    def completar_seleccionada(self) -> None:
        id_tarea = self._id_seleccionado()
        if id_tarea is None:
            return
        tarea = self.gestor.completar_tarea(id_tarea)
        self.registrar(f"Completada {tarea.id} «{tarea.descripcion}»: se quitó del montículo y del AVL.")
        self._despues_de_modificar()

    def eliminar_seleccionada(self) -> None:
        id_tarea = self._id_seleccionado()
        if id_tarea is None:
            return
        tarea = self.gestor.buscar_tarea(id_tarea)
        if not messagebox.askyesno("Eliminar tarea",
                                   f"¿Eliminar la tarea {id_tarea} «{tarea.descripcion}»?\n"
                                   "No quedará en la lista de completadas.", parent=self.raiz):
            return
        self.gestor.eliminar_tarea(id_tarea)
        self.registrar(f"Eliminada {id_tarea} «{tarea.descripcion}» del montículo y del AVL.")
        self._despues_de_modificar()
        self.limpiar_formulario()

    def cargar_ejemplo(self) -> None:
        agregadas: List[Tarea] = []
        rotaciones = self._rotaciones_de(lambda: agregadas.extend(cargar_ejemplo_enunciado(self.gestor)))
        if not agregadas:
            self.registrar("Las tareas 101, 102 y 103 ya estaban cargadas.")
            return
        for tarea in agregadas:
            self.registrar(f"Agregada {tarea.id} «{tarea.descripcion}» ({tarea.prioridad.etiqueta}).")
        resumen = self._resumir_rotaciones(rotaciones)
        self.registrar(f"   AVL: {resumen} al insertar los IDs en orden creciente; "
                       f"la raíz quedó en {self.gestor.arbol.raiz.clave}.", "avl")
        siguiente = self.gestor.ver_mas_prioritaria()
        self.registrar(f"La primera de la cola es {siguiente.id} «{siguiente.descripcion}».")
        self.texto_rotaciones = f"{resumen} al cargar el ejemplo del enunciado."
        self._despues_de_modificar(registrar_rotaciones=False)
        self.var_id.set(str(self.gestor.siguiente_id()))

    def generar(self) -> None:
        try:
            cantidad = int(self.var_cantidad.get())
            if not 1 <= cantidad <= 1000:
                raise ValueError
        except ValueError:
            self._error("Cantidad inválida", "Escriba un número entre 1 y 1000.")
            return
        consecutivos = self.var_consecutivos.get()
        tareas: List[Tarea] = []
        rotaciones = self._rotaciones_de(
            lambda: tareas.extend(generar_tareas(self.gestor, cantidad, ids_consecutivos=consecutivos)))
        tipo = (f"IDs consecutivos {tareas[0].id}–{tareas[-1].id}" if consecutivos
                else "IDs aleatorios")
        resumen = self._resumir_rotaciones(rotaciones)
        self.registrar(f"Generadas {cantidad} tareas con {tipo}. El AVL hizo {resumen} y quedó con "
                       f"altura {self.gestor.arbol.altura()} para {len(self.gestor)} nodos.", "avl")
        self.texto_rotaciones = f"{resumen} al generar {cantidad} tareas."
        self._despues_de_modificar(registrar_rotaciones=False)
        self.var_id.set(str(self.gestor.siguiente_id()))

    def vaciar(self) -> None:
        if len(self.gestor) == 0 and not self.gestor.completadas:
            return
        if not messagebox.askyesno("Vaciar todo", "¿Borrar todas las tareas pendientes y completadas?",
                                   parent=self.raiz):
            return
        self.gestor.reiniciar()
        self.texto_rotaciones = "Todavía no hay rotaciones."
        self._limpiar_busqueda()
        self.lbl_busqueda.configure(text="Escriba un ID y pulse Buscar.", style="Suave.TLabel")
        self.registrar("Se vaciaron el montículo y el árbol AVL.")
        self.refrescar()
        self.limpiar_formulario()

    def medir_busquedas(self) -> None:
        arbol = self.gestor.arbol
        n = len(arbol)
        if n == 0:
            messagebox.showinfo("Sin datos", "Agregue o genere tareas primero.", parent=self.raiz)
            return
        ids = arbol.claves()
        consultas = [random.choice(ids) for _ in range(1000)]

        inicio = time.perf_counter()
        for id_tarea in consultas:
            arbol.buscar(id_tarea)
        microsegundos = (time.perf_counter() - inicio) * 1e6 / len(consultas)

        pasos = [len(arbol.buscar_con_camino(id_tarea)[1]) for id_tarea in consultas]
        promedio, peor = sum(pasos) / len(pasos), max(pasos)
        mensaje = (
            f"1000 búsquedas de IDs al azar entre {n} tareas:\n\n"
            f"•  Comparaciones promedio: {promedio:.2f}\n"
            f"•  Peor caso: {peor} comparaciones (altura del árbol: {arbol.altura()})\n"
            f"•  log₂(n) = {math.log2(n):.2f}\n"
            f"•  Tiempo promedio: {microsegundos:.2f} µs por búsqueda\n\n"
            f"Recorriendo una lista sin orden se necesitarían en promedio unas "
            f"{(n + 1) / 2:.0f} comparaciones."
        )
        self.registrar(f"Medición AVL: n={n}, {promedio:.2f} comparaciones promedio, peor {peor}, "
                       f"{microsegundos:.2f} µs por búsqueda.", "avl")
        messagebox.showinfo("Rendimiento de la búsqueda en el AVL", mensaje, parent=self.raiz)

    # ==================================================================
    # Utilidades
    # ==================================================================
    def registrar(self, mensaje: str, etiqueta: str = "") -> None:
        self.registro.configure(state="normal")
        self.registro.insert("end", datetime.now().strftime("%H:%M:%S  "), "hora")
        self.registro.insert("end", mensaje + "\n", etiqueta)
        if int(self.registro.index("end-1c").split(".")[0]) > 500:
            self.registro.delete("1.0", "100.0")
        self.registro.see("end")
        self.registro.configure(state="disabled")

    def _despues_de_modificar(self, registrar_rotaciones: bool = True) -> None:
        if registrar_rotaciones:
            rotaciones = self.gestor.ultimas_rotaciones
            for rotacion in rotaciones:
                self.registrar(f"   AVL: {rotacion.descripcion()}", "avl")
            self.texto_rotaciones = ("; ".join(r.descripcion() for r in rotaciones)
                                     if rotaciones else "sin rotaciones (el árbol seguía equilibrado).")
        self._limpiar_busqueda()
        self.refrescar()

    def _rotaciones_de(self, accion) -> dict:
        """Ejecuta `accion` y devuelve cuántas rotaciones de cada caso hizo el AVL."""
        antes = dict(self.gestor.arbol.conteo_rotaciones)
        accion()
        despues = self.gestor.arbol.conteo_rotaciones
        return {caso: despues[caso] - antes[caso] for caso in despues}

    @staticmethod
    def _resumir_rotaciones(rotaciones: dict) -> str:
        total = sum(rotaciones.values())
        if total == 0:
            return "0 rotaciones"
        detalle = ", ".join(f"{caso}: {n}" for caso, n in rotaciones.items() if n)
        return f"{total} {'rotación' if total == 1 else 'rotaciones'} ({detalle})"

    def _limpiar_busqueda(self) -> None:
        self.camino_busqueda = []
        self.busqueda_encontrada = False

    def _id_seleccionado(self) -> Optional[int]:
        seleccion = self.lista.selection()
        if not seleccion:
            messagebox.showinfo("Sin selección", "Seleccione una tarea en la pestaña «Lista de tareas».",
                                parent=self.raiz)
            return None
        return int(seleccion[0])

    def _seleccionar(self, id_tarea: int) -> None:
        iid = str(id_tarea)
        if self.lista.exists(iid):
            self.lista.selection_set(iid)
            self.lista.see(iid)

    def _al_seleccionar(self, _evento: tk.Event) -> None:
        seleccion = self.lista.selection()
        if not seleccion:
            return
        tarea = self.gestor.buscar_tarea(int(seleccion[0]))
        if tarea is None:
            return
        self.var_id.set(str(tarea.id))
        self.var_descripcion.set(tarea.descripcion)
        self.var_prioridad.set(tarea.prioridad.etiqueta)
        self.var_fecha.set(tarea.fecha_vencimiento.isoformat())
        self.var_categoria.set(tarea.categoria)

    def _error(self, titulo: str, error) -> None:
        self.registrar(f"{titulo}: {error}", "error")
        messagebox.showerror(titulo, str(error), parent=self.raiz)

    @staticmethod
    def _poner_texto(widget: tk.Text, texto: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", texto)
        widget.configure(state="disabled")
