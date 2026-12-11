"""
Montículo binario máximo (max-heap) para la cola de prioridad.

El montículo es un árbol binario completo guardado dentro de una lista:

    - la raíz está en la posición 0
    - los hijos del nodo i están en 2*i + 1 (izquierdo) y 2*i + 2 (derecho)
    - el padre del nodo i está en (i - 1) // 2

Propiedad de montículo máximo: la prioridad de cada nodo es MAYOR O IGUAL
que la de sus hijos. Por eso el elemento más prioritario siempre está en la
raíz (posición 0) y se puede consultar en O(1).

Además de la lista, se guarda un diccionario  identificador -> posición.
Así se puede eliminar o actualizar cualquier elemento (no solo la raíz) en
O(log n), algo necesario cuando el usuario completa una tarea que no es la
primera de la cola o le cambia la prioridad.

Complejidades:
    insertar ........... O(log n)
    ver_maximo ......... O(1)
    extraer_maximo ..... O(log n)
    eliminar(id) ....... O(log n)
    actualizar(id) ..... O(log n)
"""

from __future__ import annotations

from typing import Callable, Dict, Generic, Hashable, List, TypeVar

T = TypeVar("T")


class MonticuloVacioError(IndexError):
    """Se intentó consultar o extraer de un montículo vacío."""


class MonticuloMaximo(Generic[T]):
    """Montículo binario máximo indexado.

    Parámetros
    ----------
    prioridad:
        Función que recibe un elemento y devuelve un valor comparable.
        Un valor MAYOR significa MÁS prioridad.
    identificador:
        Función que devuelve un identificador único (hashable) del elemento.
        Se usa para ubicar el elemento dentro del arreglo.
    """

    def __init__(
        self,
        prioridad: Callable[[T], object],
        identificador: Callable[[T], Hashable],
    ) -> None:
        self._datos: List[T] = []
        self._posicion: Dict[Hashable, int] = {}
        self._prioridad = prioridad
        self._identificador = identificador

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return len(self._datos)

    def __contains__(self, identificador: Hashable) -> bool:
        return identificador in self._posicion

    def esta_vacio(self) -> bool:
        return not self._datos

    def ver_maximo(self) -> T:
        """Devuelve (sin sacarlo) el elemento de mayor prioridad. O(1)."""
        if not self._datos:
            raise MonticuloVacioError("El montículo está vacío")
        return self._datos[0]

    def como_lista(self) -> List[T]:
        """Copia del arreglo interno, en el orden en que está guardado."""
        return list(self._datos)

    def posicion_de(self, identificador: Hashable) -> int:
        """Posición (índice del arreglo) donde está el elemento."""
        return self._posicion[identificador]

    def elementos_por_prioridad(self) -> List[T]:
        """Lista de elementos en el orden en que saldrían de la cola.

        No modifica el montículo: trabaja sobre una copia y le hace
        extracciones sucesivas (como en heapsort). O(n log n).
        """
        copia: MonticuloMaximo[T] = MonticuloMaximo(self._prioridad, self._identificador)
        copia._datos = list(self._datos)
        copia._posicion = dict(self._posicion)
        return [copia.extraer_maximo() for _ in range(len(copia))]

    # ------------------------------------------------------------------
    # Operaciones
    # ------------------------------------------------------------------
    def insertar(self, elemento: T) -> None:
        """Agrega el elemento al final del arreglo y lo hace subir. O(log n)."""
        ident = self._identificador(elemento)
        if ident in self._posicion:
            raise ValueError(f"Ya existe un elemento con identificador {ident!r}")
        self._datos.append(elemento)
        ultimo = len(self._datos) - 1
        self._posicion[ident] = ultimo
        self._subir(ultimo)

    def extraer_maximo(self) -> T:
        """Saca y devuelve el elemento de mayor prioridad (la raíz). O(log n)."""
        if not self._datos:
            raise MonticuloVacioError("El montículo está vacío")
        return self._quitar_en(0)

    def eliminar(self, identificador: Hashable) -> T:
        """Saca un elemento cualquiera a partir de su identificador. O(log n)."""
        if identificador not in self._posicion:
            raise KeyError(identificador)
        return self._quitar_en(self._posicion[identificador])

    def actualizar(self, identificador: Hashable) -> None:
        """Reubica un elemento cuya prioridad cambió. O(log n).

        Si ahora es más prioritario que su padre, sube; si no, baja.
        """
        if identificador not in self._posicion:
            raise KeyError(identificador)
        self._reubicar(self._posicion[identificador])

    # ------------------------------------------------------------------
    # Verificación (se usa en las pruebas)
    # ------------------------------------------------------------------
    def es_valido(self) -> bool:
        """Comprueba la propiedad de montículo y el índice de posiciones."""
        for i in range(1, len(self._datos)):
            padre = (i - 1) // 2
            if self._es_mayor(self._datos[i], self._datos[padre]):
                return False
        if len(self._posicion) != len(self._datos):
            return False
        return all(
            self._posicion.get(self._identificador(elem)) == i
            for i, elem in enumerate(self._datos)
        )

    # ------------------------------------------------------------------
    # Funciones internas
    # ------------------------------------------------------------------
    def _es_mayor(self, a: T, b: T) -> bool:
        return self._prioridad(a) > self._prioridad(b)

    def _intercambiar(self, i: int, j: int) -> None:
        datos = self._datos
        datos[i], datos[j] = datos[j], datos[i]
        self._posicion[self._identificador(datos[i])] = i
        self._posicion[self._identificador(datos[j])] = j

    def _subir(self, i: int) -> None:
        """Mientras el nodo sea más prioritario que su padre, intercambiarlos."""
        while i > 0:
            padre = (i - 1) // 2
            if not self._es_mayor(self._datos[i], self._datos[padre]):
                break
            self._intercambiar(i, padre)
            i = padre

    def _bajar(self, i: int) -> None:
        """Mientras algún hijo sea más prioritario, intercambiar con el mayor."""
        n = len(self._datos)
        while True:
            izquierdo, derecho = 2 * i + 1, 2 * i + 2
            mayor = i
            if izquierdo < n and self._es_mayor(self._datos[izquierdo], self._datos[mayor]):
                mayor = izquierdo
            if derecho < n and self._es_mayor(self._datos[derecho], self._datos[mayor]):
                mayor = derecho
            if mayor == i:
                break
            self._intercambiar(i, mayor)
            i = mayor

    def _reubicar(self, i: int) -> None:
        if i > 0 and self._es_mayor(self._datos[i], self._datos[(i - 1) // 2]):
            self._subir(i)
        else:
            self._bajar(i)

    def _quitar_en(self, i: int) -> T:
        """Quita el elemento de la posición i.

        Se intercambia con el último, se saca el último (O(1)) y el elemento
        que quedó en la posición i se reubica subiendo o bajando.
        """
        ultimo = len(self._datos) - 1
        self._intercambiar(i, ultimo)
        elemento = self._datos.pop()
        del self._posicion[self._identificador(elemento)]
        if i < len(self._datos):
            self._reubicar(i)
        return elemento
