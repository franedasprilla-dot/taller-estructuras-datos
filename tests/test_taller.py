import importlib.util
import os
import random
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("punto1_heapsort", "punto2_bst", "punto3_avl"):
    sys.path.insert(0, os.path.join(RAIZ, sub))

from heapsort import heapsort
from bst import BST, SECUENCIA as SEQ_BST
from avl import AVL, SECUENCIA as SEQ_AVL


def _cargar(ruta, nombre):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(RAIZ, ruta))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


has_cycle = _cargar("punto5_hackerrank/detect_cycle/solution.py", "ciclo").has_cycle


class Node:
    def __init__(self, data):
        self.data = data
        self.next = None
largest = _cargar("punto5_hackerrank/largest_rectangle/solution.py", "lr").largestRectangle


def _brute(h):
    best = 0
    for i in range(len(h)):
        m = h[i]
        for j in range(i, len(h)):
            m = min(m, h[j])
            best = max(best, m * (j - i + 1))
    return best


class TestHeapsort(unittest.TestCase):
    def test_taller(self):
        self.assertEqual(heapsort([8, 9, 11, 15, 19, 20, 21, 7, 3, 2]),
                         [2, 3, 7, 8, 9, 11, 15, 19, 20, 21])

    def test_aleatorio(self):
        for _ in range(200):
            a = [random.randint(-50, 50) for _ in range(random.randint(0, 30))]
            self.assertEqual(heapsort(a), sorted(a))


class TestBST(unittest.TestCase):
    def test_taller(self):
        t = BST()
        for k in SEQ_BST:
            t.insertar(k)
        self.assertEqual(t.raiz.clave, 8)
        self.assertEqual(t.inorden(), list(range(1, 22)))
        self.assertEqual(t.altura(), 7)


class TestAVL(unittest.TestCase):
    def test_taller(self):
        t = AVL()
        for k in SEQ_AVL:
            t.insertar(k)
        self.assertEqual(t.raiz.clave, 7)
        self.assertEqual(t.altura(), 5)
        self.assertTrue(t.esta_balanceado())
        self.assertEqual(t.inorden(), list(range(1, 22)))
        self.assertEqual(len(t.rotaciones), 14)

    def test_aleatorio(self):
        for _ in range(100):
            t = AVL()
            for k in random.sample(range(1000), 50):
                t.insertar(k)
            self.assertTrue(t.esta_balanceado())


class TestHackerRank(unittest.TestCase):
    def test_ciclo(self):
        nodos = [Node(i) for i in range(5)]
        for a, b in zip(nodos, nodos[1:]):
            a.next = b
        self.assertEqual(has_cycle(nodos[0]), 0)
        nodos[4].next = nodos[2]
        self.assertEqual(has_cycle(nodos[0]), 1)
        self.assertEqual(has_cycle(None), 0)

    def test_rectangulo(self):
        self.assertEqual(largest([1, 2, 3, 4, 5]), 9)
        self.assertEqual(largest([5]), 5)
        for _ in range(500):
            a = [random.randint(1, 10) for _ in range(random.randint(1, 15))]
            self.assertEqual(largest(a), _brute(a))


if __name__ == "__main__":
    unittest.main()
