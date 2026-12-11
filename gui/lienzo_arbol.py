"""Widget que dibuja un árbol binario en un Canvas con barras de desplazamiento.

Sirve tanto para el montículo (nodos = posiciones del arreglo) como para el
árbol AVL (nodos = objetos NodoAVL): quien llama le dice cómo obtener los
hijos, el texto y los colores de cada nodo.

Distribución: la coordenada x de cada nodo es su posición en el recorrido
inorden y la y es su profundidad. Así nunca se superponen nodos, sin
importar la forma del árbol.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any, Callable, Dict, Optional, Set, Tuple

COLOR_ARISTA = "#b8bec7"
COLOR_TEXTO = "#1f2937"
COLOR_SUAVE = "#6b7280"


class LienzoArbol(ttk.Frame):
    def __init__(self, padre: tk.Misc, escala: float = 1.0, max_niveles: int = 8) -> None:
        super().__init__(padre)
        self.escala = escala
        self.max_niveles = max_niveles  # 8 niveles = hasta 255 nodos dibujados

        self.canvas = tk.Canvas(self, width=self._px(400), height=self._px(160),
                                background="white", highlightthickness=1,
                                highlightbackground="#d9dde3")
        barra_x = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        barra_y = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=barra_x.set, yscrollcommand=barra_y.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        barra_y.grid(row=0, column=1, sticky="ns")
        barra_x.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        familia = tkfont.nametofont("TkDefaultFont").actual("family")
        self._fuente_nodo = tkfont.Font(family=familia, size=-self._px(13), weight="bold")
        self._fuente_nodo_chica = tkfont.Font(family=familia, size=-self._px(10), weight="bold")
        self._fuente_detalle = tkfont.Font(family=familia, size=-self._px(10))
        self._fuente_aviso = tkfont.Font(family=familia, size=-self._px(13))

        self._ultimo_dibujo: Optional[tuple] = None
        self._redibujo_pendiente: Optional[str] = None
        self.canvas.bind("<Configure>", self._al_cambiar_tamano)
        self._activar_rueda_del_raton()

    # ------------------------------------------------------------------
    def dibujar(
        self,
        raiz: Any,
        hijos: Callable[[Any], Tuple[Any, Any]],
        etiqueta: Callable[[Any], str],
        detalle: Callable[[Any], str],
        estilo: Callable[[Any], Tuple[str, str, float]],
        mensaje_vacio: str = "Árbol vacío",
        resaltar_arista: Optional[Callable[[Any, Any], bool]] = None,
    ) -> None:
        """Dibuja el árbol.

        raiz              nodo raíz o None si está vacío
        hijos(n)          -> (hijo_izquierdo, hijo_derecho), None si no hay
        etiqueta(n)       texto dentro del círculo
        detalle(n)        texto pequeño debajo del círculo
        estilo(n)         -> (color de relleno, color de borde, grosor de borde)
        resaltar_arista(padre, hijo) -> True para pintar esa arista resaltada
        """
        self._ultimo_dibujo = (raiz, hijos, etiqueta, detalle, estilo, mensaje_vacio, resaltar_arista)
        c = self.canvas
        c.delete("all")

        if raiz is None:
            c.create_text(self._px(20), self._px(20), text=mensaje_vacio, anchor="nw",
                          fill=COLOR_SUAVE, font=self._fuente_aviso)
            c.configure(scrollregion=(0, 0, 1, 1))
            return

        # 1) Calcular (columna, nivel) de cada nodo con un recorrido inorden
        posiciones: Dict[Any, Tuple[int, int]] = {}
        ocultos: Set[Any] = set()  # nodos con hijos que no se dibujan por el límite
        columna = 0

        def ubicar(nodo: Any, nivel: int) -> None:
            nonlocal columna
            if nodo is None:
                return
            izq, der = hijos(nodo)
            if nivel + 1 >= self.max_niveles and (izq is not None or der is not None):
                ocultos.add(nodo)
                izq = der = None
            ubicar(izq, nivel + 1)
            posiciones[nodo] = (columna, nivel)
            columna += 1
            ubicar(der, nivel + 1)

        ubicar(raiz, 0)

        # 2) Pasar a píxeles y centrar si sobra espacio
        sep_x, sep_y, radio, margen = self._px(48), self._px(64), self._px(19), self._px(30)
        ancho_arbol = (columna - 1) * sep_x
        ancho_visible = max(c.winfo_width(), 1)
        desplazamiento = max(margen, (ancho_visible - ancho_arbol) / 2)

        def xy(nodo: Any) -> Tuple[float, float]:
            col, niv = posiciones[nodo]
            return desplazamiento + col * sep_x, margen + niv * sep_y

        # 3) Aristas (primero, para que queden debajo de los nodos)
        for nodo in posiciones:
            x1, y1 = xy(nodo)
            for hijo in hijos(nodo):
                if hijo is None or hijo not in posiciones:
                    continue
                x2, y2 = xy(hijo)
                resaltada = bool(resaltar_arista and resaltar_arista(nodo, hijo))
                c.create_line(x1, y1, x2, y2,
                              fill="#2563eb" if resaltada else COLOR_ARISTA,
                              width=self._px(3 if resaltada else 1.5))
            if nodo in ocultos:
                c.create_line(x1, y1 + radio, x1, y1 + radio + self._px(14),
                              fill=COLOR_ARISTA, dash=(2, 2))
                c.create_text(x1, y1 + radio + self._px(22), text="…", fill=COLOR_SUAVE,
                              font=self._fuente_detalle)

        # 4) Nodos
        for nodo in posiciones:
            x, y = xy(nodo)
            relleno, borde, grosor = estilo(nodo)
            c.create_oval(x - radio, y - radio, x + radio, y + radio,
                          fill=relleno, outline=borde, width=self._px(grosor))
            texto = etiqueta(nodo)
            fuente = self._fuente_nodo if len(texto) <= 4 else self._fuente_nodo_chica
            c.create_text(x, y, text=texto, fill=COLOR_TEXTO, font=fuente)
            id_texto = c.create_text(x, y + radio + self._px(9), text=detalle(nodo), fill=COLOR_SUAVE,
                                     font=self._fuente_detalle)
            # Fondo blanco detrás del texto para que las aristas no lo tapen
            x0, y0, x1, y1 = c.bbox(id_texto)
            fondo = c.create_rectangle(x0 - 1, y0, x1 + 1, y1, fill="white", outline="")
            c.tag_lower(fondo, id_texto)

        if ocultos:
            c.create_text(self._px(10), self._px(8), anchor="nw", fill=COLOR_SUAVE,
                          font=self._fuente_detalle,
                          text=f"Se muestran los primeros {self.max_niveles} niveles "
                               f"(«…» = hay más nodos debajo).")

        x0, y0, x1, y1 = c.bbox("all")
        c.configure(scrollregion=(min(0, x0) - margen / 2, 0, x1 + margen, y1 + margen / 2))

    # ------------------------------------------------------------------
    def _px(self, valor: float) -> int:
        return max(1, round(valor * self.escala))

    def _al_cambiar_tamano(self, _evento: tk.Event) -> None:
        # Volver a centrar el árbol cuando cambia el tamaño de la ventana
        if self._ultimo_dibujo is None:
            return
        if self._redibujo_pendiente is not None:
            self.after_cancel(self._redibujo_pendiente)
        self._redibujo_pendiente = self.after(80, self._redibujar)

    def _redibujar(self) -> None:
        self._redibujo_pendiente = None
        if self._ultimo_dibujo is not None:
            self.dibujar(*self._ultimo_dibujo)

    def _activar_rueda_del_raton(self) -> None:
        c = self.canvas

        def girar(evento: tk.Event) -> None:
            if getattr(evento, "num", None) == 4:
                paso = -1
            elif getattr(evento, "num", None) == 5:
                paso = 1
            else:
                paso = -1 if evento.delta > 0 else 1
            if evento.state & 0x0001:  # con Shift: desplazamiento horizontal
                c.xview_scroll(paso, "units")
            else:
                c.yview_scroll(paso, "units")

        eventos = ("<MouseWheel>", "<Shift-MouseWheel>", "<Button-4>", "<Button-5>",
                   "<Shift-Button-4>", "<Shift-Button-5>")

        def entrar(_e: tk.Event) -> None:
            for ev in eventos:
                c.bind_all(ev, girar)

        def salir(_e: tk.Event) -> None:
            for ev in eventos:
                c.unbind_all(ev)

        c.bind("<Enter>", entrar)
        c.bind("<Leave>", salir)
