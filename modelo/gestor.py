"""
Gestor de tareas: integra las dos estructuras de datos.

    - MonticuloMaximo  -> cola de prioridad (¿cuál es la tarea más urgente?)
    - ArbolAVL         -> índice por ID       (¿dónde está la tarea 102?)

Ambas estructuras guardan referencias al MISMO objeto Tarea, así que una
tarea existe una sola vez en memoria y las dos estructuras siempre deben
tener exactamente las mismas tareas. Cada operación del gestor actualiza
las dos a la vez.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional, Tuple, Union

from estructuras import ArbolAVL, MonticuloMaximo, Rotacion

from .tarea import Prioridad, Tarea, convertir_fecha


class TareaDuplicadaError(ValueError):
    """Ya existe una tarea con ese ID."""


class TareaNoEncontradaError(LookupError):
    """No existe una tarea con ese ID."""


class GestorTareas:
    def __init__(self) -> None:
        self._cola: MonticuloMaximo[Tarea] = MonticuloMaximo(
            prioridad=Tarea.clave_prioridad,
            identificador=lambda tarea: tarea.id,
        )
        self._indice = ArbolAVL()
        self._contador_llegada = 0
        self.completadas: List[Tarea] = []

    # ------------------------------------------------------------------
    # Acceso de solo lectura a las estructuras (para la interfaz y pruebas)
    # ------------------------------------------------------------------
    @property
    def monticulo(self) -> MonticuloMaximo[Tarea]:
        return self._cola

    @property
    def arbol(self) -> ArbolAVL:
        return self._indice

    @property
    def ultimas_rotaciones(self) -> List[Rotacion]:
        """Rotaciones que hizo el AVL en la última inserción o eliminación."""
        return list(self._indice.ultimas_rotaciones)

    def __len__(self) -> int:
        return len(self._indice)

    def __contains__(self, id_tarea: int) -> bool:
        return id_tarea in self._indice

    def siguiente_id(self) -> int:
        """Un ID libre: el mayor ID del árbol + 1 (o 101 si está vacío)."""
        mayor = self._indice.maximo()
        return 101 if mayor is None else mayor + 1

    # ------------------------------------------------------------------
    # Operaciones fundamentales
    # ------------------------------------------------------------------
    def agregar_tarea(
        self,
        id_tarea: int,
        descripcion: str,
        prioridad: Union[Prioridad, str, int],
        fecha_vencimiento: Union[date, str],
        categoria: str = "General",
    ) -> Tarea:
        """Crea una tarea y la inserta en el montículo Y en el árbol AVL."""
        id_tarea = self._validar_id(id_tarea)
        descripcion = (descripcion or "").strip()
        if not descripcion:
            raise ValueError("La descripción no puede estar vacía.")
        if id_tarea in self._indice:  # búsqueda O(log n) en el AVL
            raise TareaDuplicadaError(f"Ya existe una tarea con ID {id_tarea}.")

        self._contador_llegada += 1
        tarea = Tarea(
            id=id_tarea,
            descripcion=descripcion,
            prioridad=Prioridad.desde(prioridad),
            fecha_vencimiento=convertir_fecha(fecha_vencimiento),
            categoria=(categoria or "General").strip() or "General",
            orden_llegada=self._contador_llegada,
        )
        self._indice.insertar(tarea.id, tarea)  # O(log n), puede rotar
        self._cola.insertar(tarea)              # O(log n)
        return tarea

    def buscar_tarea(self, id_tarea: int) -> Optional[Tarea]:
        """Busca por ID en el árbol AVL. O(log n)."""
        return self._indice.buscar(id_tarea)

    def buscar_con_camino(self, id_tarea: int) -> Tuple[Optional[Tarea], List[int]]:
        """Igual que buscar_tarea, pero devuelve también los IDs visitados."""
        return self._indice.buscar_con_camino(id_tarea)

    def ver_mas_prioritaria(self) -> Optional[Tarea]:
        """La tarea más urgente, sin sacarla (raíz del montículo). O(1)."""
        if self._cola.esta_vacio():
            return None
        return self._cola.ver_maximo()

    def completar_mas_prioritaria(self) -> Optional[Tarea]:
        """Extrae la tarea de mayor prioridad del montículo y la quita del AVL."""
        if self._cola.esta_vacio():
            return None
        tarea = self._cola.extraer_maximo()  # O(log n)
        self._indice.eliminar(tarea.id)      # O(log n), puede rotar
        self.completadas.append(tarea)
        return tarea

    def completar_tarea(self, id_tarea: int) -> Tarea:
        """Marca como completada una tarea cualquiera (sale de ambas estructuras)."""
        tarea = self._quitar(id_tarea)
        self.completadas.append(tarea)
        return tarea

    def eliminar_tarea(self, id_tarea: int) -> Tarea:
        """Borra una tarea sin marcarla como completada."""
        return self._quitar(id_tarea)

    def actualizar_tarea(
        self,
        id_tarea: int,
        descripcion: Optional[str] = None,
        prioridad: Optional[Union[Prioridad, str, int]] = None,
        fecha_vencimiento: Optional[Union[date, str]] = None,
        categoria: Optional[str] = None,
    ) -> Tarea:
        """Modifica una tarea. Si cambia su prioridad o fecha, se reubica en el
        montículo. El ID no se puede cambiar (es la clave del AVL)."""
        tarea = self._indice.buscar(id_tarea)
        if tarea is None:
            raise TareaNoEncontradaError(f"No existe una tarea con ID {id_tarea}.")

        # Validar todo antes de modificar, para no dejar la tarea a medias
        nueva_descripcion = tarea.descripcion
        if descripcion is not None:
            nueva_descripcion = descripcion.strip()
            if not nueva_descripcion:
                raise ValueError("La descripción no puede estar vacía.")
        nueva_prioridad = Prioridad.desde(prioridad) if prioridad is not None else tarea.prioridad
        nueva_fecha = (
            convertir_fecha(fecha_vencimiento) if fecha_vencimiento is not None else tarea.fecha_vencimiento
        )

        tarea.descripcion = nueva_descripcion
        tarea.prioridad = nueva_prioridad
        tarea.fecha_vencimiento = nueva_fecha
        if categoria is not None:
            tarea.categoria = categoria.strip() or "General"

        self._cola.actualizar(tarea.id)  # sube o baja en el montículo, O(log n)
        return tarea

    # ------------------------------------------------------------------
    # Listados
    # ------------------------------------------------------------------
    def tareas_por_prioridad(self) -> List[Tarea]:
        """Tareas en el orden en que saldrían de la cola de prioridad."""
        return self._cola.elementos_por_prioridad()

    def tareas_por_id(self) -> List[Tarea]:
        """Tareas ordenadas por ID (recorrido inorden del AVL)."""
        return [tarea for _, tarea in self._indice.inorden()]

    def reiniciar(self) -> None:
        self.__init__()

    def es_consistente(self) -> bool:
        """Ambas estructuras son válidas y contienen exactamente las mismas tareas."""
        if not (self._cola.es_valido() and self._indice.es_valido()):
            return False
        ids_cola = sorted(t.id for t in self._cola.como_lista())
        return ids_cola == self._indice.claves()

    # ------------------------------------------------------------------
    # Internos
    # ------------------------------------------------------------------
    @staticmethod
    def _validar_id(id_tarea: Union[int, str]) -> int:
        try:
            valor = int(str(id_tarea).strip())
        except ValueError:
            raise ValueError(f"El ID debe ser un número entero (se recibió {id_tarea!r}).") from None
        if valor < 0:
            raise ValueError("El ID no puede ser negativo.")
        return valor

    def _quitar(self, id_tarea: int) -> Tarea:
        if id_tarea not in self._indice:
            raise TareaNoEncontradaError(f"No existe una tarea con ID {id_tarea}.")
        tarea = self._indice.eliminar(id_tarea)  # O(log n), puede rotar
        self._cola.eliminar(id_tarea)            # O(log n)
        return tarea
