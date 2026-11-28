# Punto 4: Árbol rojinegro, inserción del 3

Árbol dado: raíz 13 (N); 8 (R) y 17 (R); 1 (N), 11 (N), 15 (N), 25 (N); 6 (R) hijo derecho de 1; 22 (R) y 27 (R) hijos de 25.

## Procedimiento
1. **Inserción tipo BST:** 3 < 13, 3 < 8, 3 > 1, 3 < 6 → el 3 queda como hijo izquierdo del 6, pintado de **rojo**.
2. **Doble rojo:** el padre (6) también es rojo.
3. **Tío:** el abuelo es el 1 (negro) y su otro hijo (tío) es NIL, que es negro → se necesitan **rotaciones**.
4. **Caso triángulo:** el 6 es hijo derecho del 1 y el 3 es hijo izquierdo del 6 → **rotación derecha en el 6**.
5. **Rotación izquierda en el 1** y **recoloreo:** el 3 queda negro; el 1 y el 6 quedan rojos.

## Resultado
```
                 13(N)
             ┌─────┴──────┐
           8(R)          17(R)
         ┌──┴──┐        ┌──┴──┐
       3(N)  11(N)    15(N)  25(N)
      ┌─┴─┐                  ┌─┴─┐
    1(R) 6(R)              22(R) 27(R)
```
Todos los caminos de la raíz a NIL tienen 2 nodos negros, la raíz es negra y no hay rojos consecutivos.

## Diagramas
En `../docs/figuras/`: `rb_0.png` (original), `rb_1.png` (inserción), `rb_2.png` (rotación derecha) y `rb_3.png` (resultado final). Los nodos rojos se dibujan en gris claro.
