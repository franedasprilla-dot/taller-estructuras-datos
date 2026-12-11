"""Definición de una tarea del sistema de productividad."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import IntEnum
from typing import Optional, Tuple, Union


class Prioridad(IntEnum):
    """Nivel de importancia. El número más alto es el más urgente."""

    BAJA = 1
    MEDIA = 2
    ALTA = 3

    @property
    def etiqueta(self) -> str:
        return self.name.capitalize()  # "Alta", "Media", "Baja"

    @classmethod
    def desde(cls, valor: Union["Prioridad", str, int]) -> "Prioridad":
        """Convierte 'alta', 'Media', 3, Prioridad.ALTA, ... en una Prioridad."""
        if isinstance(valor, Prioridad):
            return valor
        if isinstance(valor, int):
            return cls(valor)
        texto = str(valor).strip().upper()
        if texto in cls.__members__:
            return cls[texto]
        raise ValueError(f"Prioridad inválida: {valor!r}. Use Alta, Media o Baja.")


def convertir_fecha(valor: Union[date, str]) -> date:
    """Acepta un objeto date, 'AAAA-MM-DD' o 'DD/MM/AAAA'."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor).strip()
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            pass
    raise ValueError(f"Fecha inválida: {valor!r}. Use AAAA-MM-DD o DD/MM/AAAA.")


@dataclass
class Tarea:
    id: int
    descripcion: str
    prioridad: Prioridad
    fecha_vencimiento: date
    categoria: str = "General"
    # Lo asigna el gestor: 1 para la primera tarea agregada, 2 para la segunda...
    # Sirve para desempatar tareas con igual prioridad y fecha (sale primero
    # la que llegó primero).
    orden_llegada: int = 0

    def clave_prioridad(self) -> Tuple[int, int, int]:
        """Valor que usa el montículo para comparar tareas (mayor = más urgente).

        Se compara como tupla, en este orden:
          1. prioridad: Alta (3) > Media (2) > Baja (1)
          2. fecha de vencimiento: la que vence antes es más urgente
             (por eso va con signo negativo)
          3. orden de llegada: a igualdad de todo, la más antigua primero
        """
        return (
            int(self.prioridad),
            -self.fecha_vencimiento.toordinal(),
            -self.orden_llegada,
        )

    def dias_restantes(self, hoy: Optional[date] = None) -> int:
        hoy = hoy or date.today()
        return (self.fecha_vencimiento - hoy).days

    def esta_vencida(self, hoy: Optional[date] = None) -> bool:
        return self.dias_restantes(hoy) < 0

    def __str__(self) -> str:
        return (
            f"[{self.id}] {self.descripcion} "
            f"(Prioridad: {self.prioridad.etiqueta}, vence {self.fecha_vencimiento.isoformat()})"
        )
