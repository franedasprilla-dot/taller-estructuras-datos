# Taller de Estructuras de Datos

**Asignatura:** Análisis y Diseño de Algoritmos
**Estudiante:** Franed Estiwark Asprilla Cabezas
**Código:** 202366399-2724

Taller sobre heapsort, árbol binario de búsqueda, AVL, árbol rojinegro y dos problemas de HackerRank.

## Estructura del repositorio

```
.
├── punto1_heapsort/          Heapsort con traza paso a paso
├── punto2_bst/               Árbol binario de búsqueda
├── punto3_avl/               Árbol AVL con registro de rotaciones
├── punto4_rojinegro/         Inserción del 3 en el árbol rojinegro (explicación)
├── punto5_hackerrank/
│   ├── detect_cycle/         Detect a Cycle in a Linked List
│   └── largest_rectangle/    Largest Rectangle
├── tests/                    Pruebas automáticas
├── evidencias/               Capturas de HackerRank (todos los casos aprobados)
└── docs/                     Informe en Word y diagramas de los árboles
```

## Resumen de resultados

| Punto | Tema | Resultado |
|---|---|---|
| 1 | Heapsort | `2, 3, 7, 8, 9, 11, 15, 19, 20, 21` |
| 2 | BST | 21 nodos, raíz 8, altura 7 |
| 3 | AVL | 21 nodos, raíz 7, altura 5, 14 rotaciones |
| 4 | Rojinegro | Rotación derecha en 6, izquierda en 1 y recoloreo; el 3 sube como nodo negro |
| 5 | HackerRank | Floyd O(n) y pila monótona O(n) |

## Cómo ejecutar (Python 3.8+, sin dependencias)

```bash
python punto1_heapsort/heapsort.py
python punto2_bst/bst.py
python punto3_avl/avl.py
python -m unittest discover tests -v
```

## Problemas de HackerRank

- [Detect a Cycle in a Linked List](https://www.hackerrank.com/challenges/detect-whether-a-linked-list-contains-a-cycle/problem): [`solution.py`](punto5_hackerrank/detect_cycle/solution.py)
- [Largest Rectangle](https://www.hackerrank.com/challenges/largest-rectangle/problem): [`solution.py`](punto5_hackerrank/largest_rectangle/solution.py)

Las capturas con todas las pruebas aprobadas van en la carpeta [`evidencias/`](evidencias/).

## Informe

El desarrollo completo con diagramas está en [`docs/Taller_Estructuras_de_Datos_Asprilla.docx`](docs/Taller_Estructuras_de_Datos_Asprilla.docx).
