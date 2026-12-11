"""
Árbol AVL para indexar objetos por un identificador único.

Un árbol AVL es un árbol binario de búsqueda (ABB) que se mantiene
equilibrado: en cada nodo, la diferencia de alturas entre el subárbol
izquierdo y el derecho (el *factor de equilibrio*) es -1, 0 o 1.

Cuando una inserción o eliminación rompe esa regla, el árbol se arregla
con rotaciones. Hay cuatro casos:

    Caso LL (cargado a la izquierda-izquierda) -> rotación simple a la derecha
    Caso RR (cargado a la derecha-derecha)     -> rotación simple a la izquierda
    Caso LR (izquierda-derecha)                -> rotación doble: izquierda y luego derecha
    Caso RL (derecha-izquierda)                -> rotación doble: derecha y luego izquierda

Gracias a esto la altura es siempre O(log n) (como máximo ~1.44·log2(n)),
y por eso buscar, insertar y eliminar cuestan O(log n) incluso si los
identificadores llegan ordenados (que en un ABB normal produciría una
"lista" de altura n).
"""

from __future__ import annotations

from typing import Any, Iterator, List, NamedTuple, Optional, Tuple


class ClaveDuplicadaError(ValueError):
    """Se intentó insertar una clave que ya existe en el árbol."""


class Rotacion(NamedTuple):
    """Registro de un reequilibrio hecho por el árbol."""

    caso: str   # "LL", "RR", "LR" o "RL"
    clave: Any  # clave del nodo que estaba desequilibrado

    def descripcion(self) -> str:
        textos = {
            "LL": "rotación simple a la derecha (caso LL)",
            "RR": "rotación simple a la izquierda (caso RR)",
            "LR": "rotación doble izquierda-derecha (caso LR)",
            "RL": "rotación doble derecha-izquierda (caso RL)",
        }
        return f"{textos[self.caso]} en el nodo {self.clave}"


class NodoAVL:
    __slots__ = ("clave", "valor", "izquierdo", "derecho", "altura")

    def __init__(self, clave: Any, valor: Any) -> None:
        self.clave = clave
        self.valor = valor
        self.izquierdo: Optional[NodoAVL] = None
        self.derecho: Optional[NodoAVL] = None
        self.altura = 1  # una hoja tiene altura 1; un árbol vacío, 0

    def __repr__(self) -> str:
        return f"NodoAVL({self.clave!r}, h={self.altura})"


def _altura(nodo: Optional[NodoAVL]) -> int:
    return nodo.altura if nodo is not None else 0


def factor_equilibrio(nodo: Optional[NodoAVL]) -> int:
    """altura(subárbol izquierdo) - altura(subárbol derecho)."""
    if nodo is None:
        return 0
    return _altura(nodo.izquierdo) - _altura(nodo.derecho)


class ArbolAVL:
    """Diccionario ordenado clave -> valor implementado como árbol AVL."""

    def __init__(self) -> None:
        self.raiz: Optional[NodoAVL] = None
        self._tamano = 0
        # Rotaciones que hizo la última inserción o eliminación
        # (la interfaz las muestra para ver el reequilibrio en acción).
        self.ultimas_rotaciones: List[Rotacion] = []
        # Total de reequilibrios hechos desde que se creó el árbol, por caso.
        self.conteo_rotaciones = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return self._tamano

    def __contains__(self, clave: Any) -> bool:
        return self._buscar_nodo(clave) is not None

    def altura(self) -> int:
        return _altura(self.raiz)

    def buscar(self, clave: Any) -> Optional[Any]:
        """Devuelve el valor asociado a la clave, o None si no existe. O(log n)."""
        nodo = self._buscar_nodo(clave)
        return nodo.valor if nodo is not None else None

    def buscar_con_camino(self, clave: Any) -> Tuple[Optional[Any], List[Any]]:
        """Como buscar(), pero también devuelve las claves visitadas.

        La longitud del camino es el número de comparaciones hechas,
        que nunca supera la altura del árbol.
        """
        camino: List[Any] = []
        nodo = self.raiz
        while nodo is not None:
            camino.append(nodo.clave)
            if clave == nodo.clave:
                return nodo.valor, camino
            nodo = nodo.izquierdo if clave < nodo.clave else nodo.derecho
        return None, camino

    def minimo(self) -> Optional[Any]:
        """Clave más pequeña (el nodo más a la izquierda)."""
        nodo = self.raiz
        if nodo is None:
            return None
        while nodo.izquierdo is not None:
            nodo = nodo.izquierdo
        return nodo.clave

    def maximo(self) -> Optional[Any]:
        """Clave más grande (el nodo más a la derecha)."""
        nodo = self.raiz
        if nodo is None:
            return None
        while nodo.derecho is not None:
            nodo = nodo.derecho
        return nodo.clave

    def inorden(self) -> List[Tuple[Any, Any]]:
        """Pares (clave, valor) ordenados por clave (recorrido inorden)."""
        return list(self._iterar_inorden())

    def claves(self) -> List[Any]:
        return [clave for clave, _ in self._iterar_inorden()]

    # ------------------------------------------------------------------
    # Inserción
    # ------------------------------------------------------------------
    def insertar(self, clave: Any, valor: Any) -> None:
        """Inserta la pareja clave -> valor y reequilibra. O(log n).

        Lanza ClaveDuplicadaError si la clave ya existe (las claves son únicas).
        """
        self.ultimas_rotaciones = []
        self.raiz = self._insertar(self.raiz, clave, valor)
        self._tamano += 1

    def _insertar(self, nodo: Optional[NodoAVL], clave: Any, valor: Any) -> NodoAVL:
        # 1) Inserción normal de árbol binario de búsqueda
        if nodo is None:
            return NodoAVL(clave, valor)
        if clave < nodo.clave:
            nodo.izquierdo = self._insertar(nodo.izquierdo, clave, valor)
        elif clave > nodo.clave:
            nodo.derecho = self._insertar(nodo.derecho, clave, valor)
        else:
            raise ClaveDuplicadaError(f"La clave {clave!r} ya existe en el árbol")
        # 2) De regreso hacia la raíz: actualizar altura y reequilibrar
        return self._reequilibrar(nodo)

    # ------------------------------------------------------------------
    # Eliminación
    # ------------------------------------------------------------------
    def eliminar(self, clave: Any) -> Any:
        """Elimina la clave y devuelve su valor. Reequilibra. O(log n).

        Lanza KeyError si la clave no existe.
        """
        self.ultimas_rotaciones = []
        self.raiz, valor = self._eliminar(self.raiz, clave)
        self._tamano -= 1
        return valor

    def _eliminar(self, nodo: Optional[NodoAVL], clave: Any) -> Tuple[Optional[NodoAVL], Any]:
        if nodo is None:
            raise KeyError(clave)

        if clave < nodo.clave:
            nodo.izquierdo, valor = self._eliminar(nodo.izquierdo, clave)
        elif clave > nodo.clave:
            nodo.derecho, valor = self._eliminar(nodo.derecho, clave)
        else:
            valor = nodo.valor
            # Caso 1 y 2: el nodo tiene a lo sumo un hijo -> lo reemplaza ese hijo
            if nodo.izquierdo is None:
                return nodo.derecho, valor
            if nodo.derecho is None:
                return nodo.izquierdo, valor
            # Caso 3: dos hijos -> se copia el sucesor inorden (el mínimo del
            # subárbol derecho) y luego se elimina el sucesor de ese subárbol.
            sucesor = nodo.derecho
            while sucesor.izquierdo is not None:
                sucesor = sucesor.izquierdo
            nodo.clave, nodo.valor = sucesor.clave, sucesor.valor
            nodo.derecho, _ = self._eliminar(nodo.derecho, sucesor.clave)

        return self._reequilibrar(nodo), valor

    # ------------------------------------------------------------------
    # Reequilibrio y rotaciones
    # ------------------------------------------------------------------
    def _actualizar_altura(self, nodo: NodoAVL) -> None:
        nodo.altura = 1 + max(_altura(nodo.izquierdo), _altura(nodo.derecho))

    def _reequilibrar(self, nodo: NodoAVL) -> NodoAVL:
        self._actualizar_altura(nodo)
        balance = factor_equilibrio(nodo)

        if balance > 1:  # sobra altura a la izquierda
            if factor_equilibrio(nodo.izquierdo) < 0:
                # Caso LR: primero rotar el hijo izquierdo a la izquierda
                self._registrar("LR", nodo.clave)
                nodo.izquierdo = self._rotar_izquierda(nodo.izquierdo)
            else:
                self._registrar("LL", nodo.clave)
            return self._rotar_derecha(nodo)

        if balance < -1:  # sobra altura a la derecha
            if factor_equilibrio(nodo.derecho) > 0:
                # Caso RL: primero rotar el hijo derecho a la derecha
                self._registrar("RL", nodo.clave)
                nodo.derecho = self._rotar_derecha(nodo.derecho)
            else:
                self._registrar("RR", nodo.clave)
            return self._rotar_izquierda(nodo)

        return nodo  # ya estaba equilibrado

    def _registrar(self, caso: str, clave: Any) -> None:
        self.ultimas_rotaciones.append(Rotacion(caso, clave))
        self.conteo_rotaciones[caso] += 1

    def _rotar_derecha(self, y: NodoAVL) -> NodoAVL:
        """
                y                x
               / \\             / \\
              x   C    ==>     A   y
             / \\                  / \\
            A   B                B   C
        """
        x = y.izquierdo
        assert x is not None
        y.izquierdo = x.derecho
        x.derecho = y
        self._actualizar_altura(y)
        self._actualizar_altura(x)
        return x

    def _rotar_izquierda(self, x: NodoAVL) -> NodoAVL:
        """
              x                    y
             / \\                 / \\
            A   y      ==>       x   C
               / \\             / \\
              B   C            A   B
        """
        y = x.derecho
        assert y is not None
        x.derecho = y.izquierdo
        y.izquierdo = x
        self._actualizar_altura(x)
        self._actualizar_altura(y)
        return y

    # ------------------------------------------------------------------
    # Verificación (se usa en las pruebas)
    # ------------------------------------------------------------------
    def es_valido(self) -> bool:
        """Comprueba orden de ABB, alturas guardadas, equilibrio y tamaño."""
        contador = [0]

        def revisar(nodo: Optional[NodoAVL], minimo: Any, maximo: Any) -> Tuple[bool, int]:
            if nodo is None:
                return True, 0
            contador[0] += 1
            if minimo is not None and not nodo.clave > minimo:
                return False, 0
            if maximo is not None and not nodo.clave < maximo:
                return False, 0
            ok_izq, h_izq = revisar(nodo.izquierdo, minimo, nodo.clave)
            ok_der, h_der = revisar(nodo.derecho, nodo.clave, maximo)
            altura = 1 + max(h_izq, h_der)
            ok = ok_izq and ok_der and abs(h_izq - h_der) <= 1 and nodo.altura == altura
            return ok, altura

        valido, _ = revisar(self.raiz, None, None)
        return valido and contador[0] == self._tamano

    # ------------------------------------------------------------------
    # Funciones internas
    # ------------------------------------------------------------------
    def _buscar_nodo(self, clave: Any) -> Optional[NodoAVL]:
        nodo = self.raiz
        while nodo is not None:
            if clave == nodo.clave:
                return nodo
            nodo = nodo.izquierdo if clave < nodo.clave else nodo.derecho
        return None

    def _iterar_inorden(self) -> Iterator[Tuple[Any, Any]]:
        # Versión iterativa con pila (evita recursión profunda)
        pila: List[NodoAVL] = []
        nodo = self.raiz
        while pila or nodo is not None:
            while nodo is not None:
                pila.append(nodo)
                nodo = nodo.izquierdo
            nodo = pila.pop()
            yield nodo.clave, nodo.valor
            nodo = nodo.derecho
