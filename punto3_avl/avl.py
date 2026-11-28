"""Punto 3: Árbol AVL con registro de rotaciones.

Uso:  python avl.py
"""


class Nodo:
    def __init__(self, clave):
        self.clave = clave
        self.izq = None
        self.der = None
        self.altura = 1


def _h(n):
    return n.altura if n else 0


def _actualizar(n):
    n.altura = 1 + max(_h(n.izq), _h(n.der))


def _balance(n):
    return _h(n.izq) - _h(n.der) if n else 0


def _rot_der(y):
    x = y.izq
    y.izq, x.der = x.der, y
    _actualizar(y)
    _actualizar(x)
    return x


def _rot_izq(x):
    y = x.der
    x.der, y.izq = y.izq, x
    _actualizar(x)
    _actualizar(y)
    return y


class AVL:
    def __init__(self):
        self.raiz = None
        self.rotaciones = []  # (clave insertada, nodo desbalanceado, caso)

    def insertar(self, clave):
        self.raiz = self._ins(self.raiz, clave, clave)

    def _ins(self, n, k, original):
        if n is None:
            return Nodo(k)
        if k < n.clave:
            n.izq = self._ins(n.izq, k, original)
        else:
            n.der = self._ins(n.der, k, original)
        _actualizar(n)
        b = _balance(n)
        if b > 1 and k < n.izq.clave:
            self.rotaciones.append((original, n.clave, "LL"))
            return _rot_der(n)
        if b < -1 and k > n.der.clave:
            self.rotaciones.append((original, n.clave, "RR"))
            return _rot_izq(n)
        if b > 1 and k > n.izq.clave:
            self.rotaciones.append((original, n.clave, "LR"))
            n.izq = _rot_izq(n.izq)
            return _rot_der(n)
        if b < -1 and k < n.der.clave:
            self.rotaciones.append((original, n.clave, "RL"))
            n.der = _rot_der(n.der)
            return _rot_izq(n)
        return n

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
        return _h(self.raiz)

    def esta_balanceado(self):
        def rec(n):
            if n is None:
                return True
            return abs(_balance(n)) <= 1 and rec(n.izq) and rec(n.der)

        return rec(self.raiz)

    def mostrar(self):
        def rec(n, nivel):
            if n:
                rec(n.der, nivel + 1)
                print("      " * nivel + f"{n.clave}({_balance(n):+d})")
                rec(n.izq, nivel + 1)

        rec(self.raiz, 0)


SECUENCIA = [8, 9, 11, 15, 19, 20, 21, 7, 3, 2, 1, 5, 6, 4, 13, 14, 10, 12, 17, 16, 18]

if __name__ == "__main__":
    t = AVL()
    for k in SECUENCIA:
        t.insertar(k)
    for ins, nodo, caso in t.rotaciones:
        print(f"Al insertar {ins}: desbalance en {nodo}, caso {caso}")
    print()
    t.mostrar()
    print("Raíz:", t.raiz.clave, "| Altura:", t.altura(), "| Balanceado:", t.esta_balanceado())
    print("Inorden:", t.inorden())
