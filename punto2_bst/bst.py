"""Punto 2: Árbol binario de búsqueda (BST).

Uso:  python bst.py
"""


class Nodo:
    def __init__(self, clave):
        self.clave = clave
        self.izq = None
        self.der = None


class BST:
    def __init__(self):
        self.raiz = None

    def insertar(self, clave):
        if self.raiz is None:
            self.raiz = Nodo(clave)
            return
        actual = self.raiz
        while True:
            if clave < actual.clave:
                if actual.izq is None:
                    actual.izq = Nodo(clave)
                    return
                actual = actual.izq
            else:
                if actual.der is None:
                    actual.der = Nodo(clave)
                    return
                actual = actual.der

    def inorden(self):
        out = []

        def rec(n):
            if n:
                rec(n.izq)
                out.append(n.clave)
                rec(n.der)

        rec(self.raiz)
        return out

    def altura(self):
        def rec(n):
            return 0 if n is None else 1 + max(rec(n.izq), rec(n.der))

        return rec(self.raiz)

    def mostrar(self):
        """Imprime el árbol de lado: la raíz a la izquierda."""

        def rec(n, nivel):
            if n:
                rec(n.der, nivel + 1)
                print("      " * nivel + str(n.clave))
                rec(n.izq, nivel + 1)

        rec(self.raiz, 0)


SECUENCIA = [8, 9, 11, 15, 19, 20, 21, 7, 3, 2, 1, 5, 6, 4, 13, 14, 10, 12, 17, 16, 18]

if __name__ == "__main__":
    t = BST()
    for k in SECUENCIA:
        t.insertar(k)
    t.mostrar()
    print("Inorden:", t.inorden())
    print("Altura:", t.altura())
