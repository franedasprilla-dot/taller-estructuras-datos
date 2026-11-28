"""Punto 1: Heapsort con heap máximo, mostrando cómo cambia el árbol.

Los hijos del índice i están en 2i+1 y 2i+2.
Uso:  python heapsort.py
"""


def _sift_down(a, i, size, verbose):
    """Restaura la propiedad de heap máximo hundiendo a[i]."""
    while True:
        left, right, biggest = 2 * i + 1, 2 * i + 2, i
        if left < size and a[left] > a[biggest]:
            biggest = left
        if right < size and a[right] > a[biggest]:
            biggest = right
        if biggest == i:
            return
        if verbose:
            print(f"    intercambio {a[i]} <-> {a[biggest]}")
        a[i], a[biggest] = a[biggest], a[i]
        if verbose:
            print(f"    arreglo: {a}")
        i = biggest


def heapsort(data, verbose=False):
    """Devuelve una copia ordenada de `data` (menor a mayor)."""
    a = list(data)
    n = len(a)
    if verbose:
        print(f"Arreglo inicial: {a}\n\nFASE 1: construir heap máximo")
    for i in range(n // 2 - 1, -1, -1):
        if verbose:
            print(f"  heapify en índice {i} (valor {a[i]})")
        _sift_down(a, i, n, verbose)
    if verbose:
        print(f"Heap máximo: {a}\n\nFASE 2: extraer la raíz")
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        if verbose:
            print(f"  sale {a[end]} -> {a[:end]} | {a[end:]}")
        _sift_down(a, 0, end, verbose)
        if verbose:
            print(f"  heap: {a[:end]} | ordenado: {a[end:]}")
    return a


if __name__ == "__main__":
    print("Resultado:", heapsort([8, 9, 11, 15, 19, 20, 21, 7, 3, 2], verbose=True))
