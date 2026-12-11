# Gestor de Tareas: Montículos y Árboles AVL

Este es un sistema de productividad para gestionar tareas pendientes. Usa dos estructuras de datos programadas desde cero:

- **Montículo binario máximo (max-heap):** funciona como cola de prioridad y permite saber al instante cuál es la tarea más urgente.
- **Árbol AVL:** indexa las tareas por su ID único, así que cualquier tarea se encuentra en tiempo O(log n).

El proyecto está hecho en **Python** e incluye una **interfaz gráfica en Tkinter** que dibuja el montículo y el árbol AVL a medida que se agregan, buscan y completan tareas.

![Interfaz: árbol AVL con el camino de una búsqueda resaltado](docs/captura_avl.png)

## Autor

Proyecto individual.

| Nombre | Código |
|--------|--------|
| Franed Estiwark Asprilla Cabezas | 2366399-2724 |

---

## Requisitos

- **Python 3.8 o superior.** No hay que instalar ninguna librería externa: Tkinter viene incluido con Python.
- Si al ejecutar aparece `No module named 'tkinter'`, falta instalarlo:
  - Ubuntu / Debian: `sudo apt install python3-tk`
  - Fedora: `sudo dnf install python3-tkinter`
  - macOS con Homebrew: `brew install python-tk`
  - Windows / macOS: reinstale Python desde [python.org](https://www.python.org/downloads/) (ese instalador trae Tkinter).

Para verificar la versión: `python --version` (o `python3 --version`).

## Cómo poner a funcionar el programa

1. **Descargar el proyecto**

   ```bash
   git clone https://github.com/franedasprilla-dot/gestor-tareas-heap-avl.git
   cd gestor-tareas-heap-avl
   ```

   También puede descargarlo como ZIP desde GitHub (botón **Code → Download ZIP**), descomprimirlo y abrir una terminal dentro de la carpeta.

2. **Ejecutar la interfaz gráfica** (siempre desde la carpeta del proyecto):

   | Sistema | Comando |
   |---------|---------|
   | Windows | `python main.py`  (o `py main.py`) |
   | macOS / Linux | `python3 main.py` |

   Para abrir el programa con las tres tareas del enunciado ya cargadas:

   ```bash
   python main.py --ejemplo
   ```

## Cómo ejecutarlo en Visual Studio Code

El proyecto ya trae la configuración de VS Code (carpeta `.vscode`), así que basta con abrirlo y pulsar `F5`.

1. **Instalar Python 3** desde [python.org](https://www.python.org/downloads/). En Windows, marque la casilla **Add python.exe to PATH** en la primera pantalla del instalador.
2. **Instalar [Visual Studio Code](https://code.visualstudio.com/)** y, dentro de él, la extensión **Python** de Microsoft. VS Code la sugiere apenas se abre el proyecto.
3. **Descargar el proyecto**, de una de estas dos formas:
   - En GitHub: botón **Code → Download ZIP** y descomprimir el archivo.
   - En VS Code, si tiene Git instalado: `Ctrl+Shift+P` → **Git: Clone** → pegar `https://github.com/franedasprilla-dot/gestor-tareas-heap-avl.git` → elegir dónde guardarlo.
4. En VS Code: **Archivo → Abrir carpeta…** y elegir la carpeta `gestor-tareas-heap-avl` (la que contiene `main.py`).
5. Si VS Code lo pide, elegir el intérprete de Python. También se puede hacer con `Ctrl+Shift+P` → **Python: Select Interpreter**.
6. Abrir el panel **Ejecutar y depurar** (`Ctrl+Shift+D`), elegir una configuración en la lista de arriba y pulsar `F5`:

   | Configuración | Qué hace |
   |---|---|
   | **Ejecutar el gestor de tareas** | Abre la interfaz vacía |
   | **Ejecutar con el ejemplo del enunciado** | Abre la interfaz con las tareas 101, 102 y 103 |
   | **Correr las pruebas** | Ejecuta las 40 pruebas en la terminal |

   Otra opción es abrir `main.py` y pulsar el botón ▶ de arriba a la derecha. Las pruebas también aparecen en el panel **Pruebas** (ícono de matraz).

## Cómo correr las pruebas

Desde la carpeta del proyecto:

```bash
python -m unittest -v
```

(En macOS/Linux use `python3`.) Debe terminar con `Ran 40 tests ... OK`. La prueba de la interfaz se omite automáticamente si el equipo no tiene pantalla.

| Caso de prueba del enunciado | Dónde está |
|---|---|
| **Inserción:** ingresar tareas con diferentes prioridades y verificar el orden de extracción | `tests/test_monticulo.py` → `PruebaInsercion` |
| **Eliminación:** extraer elementos y verificar que el montículo se mantiene | `tests/test_monticulo.py` → `PruebaEliminacion` |
| **Indexación:** buscar elementos aleatorios en el AVL y confirmar tiempos eficientes | `tests/test_arbol_avl.py` → `PruebaIndexacion` (50 000 nodos; compara contra búsqueda lineal) |
| **Equilibrio:** insertar una secuencia desbalanceada y verificar que el AVL se reestructura | `tests/test_arbol_avl.py` → `PruebaEquilibrio` (casos LL, RR, LR, RL e IDs 1…1023 en orden) |
| Ejemplo de funcionalidad (tareas 101, 102, 103) | `tests/test_gestor.py` → `PruebaEjemploDelEnunciado` |
| Montículo y AVL siempre sincronizados (1500 operaciones al azar) | `tests/test_gestor.py` → `PruebaConsistencia` |

---

## Uso de la interfaz

| Zona | Qué hace |
|---|---|
| **Tarea** (formulario) | Escriba ID, descripción, prioridad (Alta/Media/Baja), fecha de vencimiento (`AAAA-MM-DD` o `DD/MM/AAAA`) y categoría, y pulse **Agregar**. La tarea se inserta en el montículo y en el AVL. Si hace clic en una fila de la lista, la tarea se carga en el formulario y se puede editar con **Guardar cambios**. |
| **Buscar por ID** | Busca la tarea en el árbol AVL. Muestra el camino recorrido y el número de comparaciones, y lo resalta en azul en la pestaña *Árbol AVL*. |
| **Siguiente en la cola** | Muestra la raíz del montículo (la tarea más urgente). **Completar la más prioritaria** la extrae del montículo y la elimina del AVL. |
| **Lista de tareas** | Muestra todas las tareas pendientes, ordenadas por prioridad (el orden en que saldrían del montículo) o por ID (recorrido inorden del AVL). Desde aquí se completa o elimina la tarea seleccionada. |
| **Montículo (heap)** | Dibuja el montículo como árbol y muestra su arreglo interno. |
| **Árbol AVL** | Dibuja el árbol con la altura (`h`) y el factor de equilibrio (`fe`) de cada nodo, y muestra las rotaciones que se han hecho. **Medir 1000 búsquedas** calcula las comparaciones y el tiempo promedio. |
| **Datos de prueba** | Carga el ejemplo del enunciado o genera tareas al azar. Con **IDs consecutivos** las tareas llegan en orden creciente, que es el peor caso para un árbol binario sin equilibrar. |
| **Registro de operaciones** | Historial de todo lo que pasa, incluidas las rotaciones del AVL. |

### Demostración sugerida (para la sustentación)

1. Pulse **Cargar ejemplo del enunciado**. La primera tarea de la cola es *101 – Estudiar para el examen* (prioridad Alta). En el registro se ve que el AVL hizo una rotación RR, porque los IDs 101, 102 y 103 llegaron en orden, y que 102 quedó como raíz.
2. Busque el ID **102**: lo encuentra con 1 comparación, porque es la raíz del AVL.
3. Pulse **Completar la más prioritaria**: la tarea 101 sale del montículo y del AVL, y la siguiente pasa a ser la 102.
4. Pulse **Vaciar todo**, marque **IDs consecutivos** y genere **31** tareas. Sin rotaciones, ese árbol tendría altura 31. En la pestaña *Árbol AVL* se ve con altura 5, completamente equilibrado, después de 26 rotaciones.
5. Pulse **Medir 1000 búsquedas** para ver que cada búsqueda toma unas log₂(n) comparaciones.

---

## Estructura del proyecto

```
gestor-tareas-heap-avl/
├── main.py                  # Punto de entrada: abre la interfaz
├── .vscode/                 # Configuración para ejecutar con F5 en Visual Studio Code
├── estructuras/             # Estructuras de datos (desde cero, sin heapq ni librerías)
│   ├── monticulo.py         #   MonticuloMaximo: cola de prioridad indexada
│   └── arbol_avl.py         #   ArbolAVL: inserción, búsqueda y eliminación con rotaciones
├── modelo/                  # Lógica del sistema de tareas
│   ├── tarea.py             #   Tarea y Prioridad (Alta / Media / Baja)
│   ├── gestor.py            #   GestorTareas: mantiene el montículo y el AVL sincronizados
│   └── datos_ejemplo.py     #   Ejemplo del enunciado y generador de tareas al azar
├── gui/                     # Interfaz gráfica (Tkinter)
│   ├── app.py               #   Ventana principal
│   └── lienzo_arbol.py      #   Dibujo de árboles binarios en un Canvas
├── tests/                   # Casos de prueba (unittest)
└── docs/                    # Capturas de pantalla
```

La interfaz no implementa estructuras de datos. Solo llama al `GestorTareas`, y este a su vez usa `MonticuloMaximo` y `ArbolAVL`.

## Cómo funciona

### Cola de prioridad con montículo binario (`estructuras/monticulo.py`)

- Es un **montículo máximo** guardado en una lista. La raíz está en la posición `0`, los hijos del nodo `i` en `2i+1` y `2i+2`, y su padre en `(i-1)//2`.
- **Propiedad:** cada nodo tiene prioridad mayor o igual que la de sus hijos, así que la tarea más urgente siempre está en la raíz.
- **Insertar:** el elemento se agrega al final y *sube*, intercambiándose con su padre mientras sea más prioritario.
- **Extraer el máximo:** la raíz se intercambia con el último elemento, se saca el último y el nuevo elemento de la raíz *baja*, intercambiándose con el hijo más prioritario.
- **Eliminar o actualizar una tarea cualquiera:** el montículo guarda un diccionario `id → posición`, así que encuentra la tarea en O(1) y la reubica en O(log n). Esto hace falta para completar una tarea que no es la primera o para cambiarle la prioridad.
- **Orden de prioridad:** Alta > Media > Baja. Si hay empate, va primero la que vence antes, y si sigue el empate, la que se agregó primero (ver `Tarea.clave_prioridad`).

### Índice con árbol AVL (`estructuras/arbol_avl.py`)

- Es un árbol binario de búsqueda ordenado por ID. En cada nodo, el **factor de equilibrio** (altura izquierda − altura derecha) solo puede valer −1, 0 o 1.
- Después de cada inserción o eliminación se recalculan las alturas en el camino de regreso a la raíz. Si algún nodo queda desequilibrado, se aplica la rotación que corresponde:

  | Caso | Situación | Solución |
  |---|---|---|
  | LL | cargado a la izquierda del hijo izquierdo | rotación simple a la derecha |
  | RR | cargado a la derecha del hijo derecho | rotación simple a la izquierda |
  | LR | cargado a la derecha del hijo izquierdo | rotación izquierda en el hijo y luego derecha |
  | RL | cargado a la izquierda del hijo derecho | rotación derecha en el hijo y luego izquierda |

- Por eso la altura nunca pasa de ~1.44·log₂(n), y buscar, insertar y eliminar cuestan **O(log n)**, aunque los IDs lleguen ordenados.

### ¿Por qué se usan las dos estructuras?

El montículo sabe en O(1) cuál es la tarea más urgente, pero para encontrar la tarea con ID 102 tendría que recorrer todo el arreglo (O(n)). Con el AVL pasa lo contrario: encuentra cualquier ID en O(log n), pero no está ordenado por prioridad. El `GestorTareas` guarda **el mismo objeto `Tarea`** en las dos estructuras y actualiza ambas en cada operación.

| Operación | Estructura | Complejidad |
|---|---|---|
| Agregar tarea | AVL + montículo | O(log n) |
| Ver la más prioritaria | montículo (raíz) | O(1) |
| Completar la más prioritaria | montículo (extraer) + AVL (eliminar) | O(log n) |
| Buscar por ID | AVL | O(log n) |
| Completar / eliminar por ID | AVL + montículo (con índice de posiciones) | O(log n) |
| Cambiar prioridad | AVL (buscar) + montículo (reubicar) | O(log n) |
| Listar por prioridad | copia del montículo | O(n log n) |
| Listar por ID | recorrido inorden del AVL | O(n) |

## Correspondencia con el enunciado

| Requerimiento | Implementación |
|---|---|
| Montículo binario que administre tareas por prioridad | `MonticuloMaximo` en `estructuras/monticulo.py` |
| Inserción y extracción con prioridad, manteniendo la estructura | `insertar`, `extraer_maximo`, `_subir`, `_bajar` |
| Árbol AVL ordenado por identificador único | `ArbolAVL` en `estructuras/arbol_avl.py` |
| Inserción, búsqueda y eliminación con reequilibrio automático | `insertar`, `buscar`, `eliminar`, `_reequilibrar`, `_rotar_*` |
| Insertar en ambas estructuras | `GestorTareas.agregar_tarea` |
| Eliminar la de mayor prioridad y actualizar el índice | `GestorTareas.completar_mas_prioritaria` |
| Buscar por identificador | `GestorTareas.buscar_tarea` |
| Tarea con ID, descripción, prioridad (baja/media/alta) y vencimiento | `Tarea` y `Prioridad` en `modelo/tarea.py` |
| Agregar, actualizar y completar tareas | `agregar_tarea`, `actualizar_tarea`, `completar_tarea` |
| Casos de prueba | carpeta `tests/` (ver tabla arriba) |
| Interfaz gráfica | `gui/` (Tkinter) |
