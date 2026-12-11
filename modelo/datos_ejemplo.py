"""Datos de ejemplo y generador de tareas aleatorias (para demos y pruebas)."""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import List, Optional

from .gestor import GestorTareas
from .tarea import Prioridad, Tarea

CATEGORIAS = ["Universidad", "Trabajo", "Personal", "Hogar", "Salud"]

_DESCRIPCIONES = [
    "Estudiar cálculo integral", "Entregar el taller de física", "Escribir el informe de laboratorio",
    "Repasar para el parcial de estructuras de datos", "Responder los correos pendientes",
    "Preparar la exposición del grupo", "Leer el capítulo 4 del libro", "Actualizar la hoja de vida",
    "Avanzar en el proyecto final", "Pasar en limpio las notas de clase", "Hacer el presupuesto del mes",
    "Pedir cita médica", "Corregir errores del código", "Practicar inglés 30 minutos",
    "Organizar la bibliografía", "Pagar el recibo de internet", "Lavar la ropa", "Ir al gimnasio",
    "Comprar mercado", "Reunión con el grupo de trabajo", "Enviar el avance al profesor",
    "Resolver la guía de ejercicios", "Inscribir materias", "Renovar el carné estudiantil",
]


def cargar_ejemplo_enunciado(gestor: GestorTareas, hoy: Optional[date] = None) -> List[Tarea]:
    """Las tres tareas del 'Ejemplo de Funcionalidad' del enunciado.

    Omite las que ya existan (por si se carga dos veces).
    """
    hoy = hoy or date.today()
    ejemplo = [
        (101, "Estudiar para el examen", Prioridad.ALTA, hoy + timedelta(days=2), "Universidad"),
        (102, "Comprar útiles escolares", Prioridad.MEDIA, hoy + timedelta(days=5), "Personal"),
        (103, "Revisar correos electrónicos", Prioridad.BAJA, hoy + timedelta(days=1), "Trabajo"),
    ]
    agregadas = []
    for id_tarea, descripcion, prioridad, fecha, categoria in ejemplo:
        if id_tarea not in gestor:
            agregadas.append(gestor.agregar_tarea(id_tarea, descripcion, prioridad, fecha, categoria))
    return agregadas


def generar_tareas(
    gestor: GestorTareas,
    cantidad: int,
    ids_consecutivos: bool = False,
    semilla: Optional[int] = None,
    hoy: Optional[date] = None,
) -> List[Tarea]:
    """Agrega `cantidad` tareas al azar.

    Con ids_consecutivos=True los IDs llegan en orden creciente (n, n+1, n+2...),
    que es el peor caso para un árbol binario de búsqueda sin equilibrar:
    sirve para ver al AVL rotando.
    """
    azar = random.Random(semilla)
    hoy = hoy or date.today()
    agregadas = []

    if ids_consecutivos:
        inicio = gestor.siguiente_id()
        ids = list(range(inicio, inicio + cantidad))
    else:
        tope = max(1000, (len(gestor) + cantidad) * 10)
        ids = []
        usados = set()
        while len(ids) < cantidad:
            candidato = azar.randint(1, tope)
            if candidato not in gestor and candidato not in usados:
                usados.add(candidato)
                ids.append(candidato)

    for id_tarea in ids:
        descripcion = azar.choice(_DESCRIPCIONES)
        prioridad = azar.choice(list(Prioridad))
        fecha = hoy + timedelta(days=azar.randint(-2, 30))
        categoria = azar.choice(CATEGORIAS)
        agregadas.append(gestor.agregar_tarea(id_tarea, descripcion, prioridad, fecha, categoria))
    return agregadas
