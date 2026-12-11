"""
Gestor de Tareas con cola de prioridad (montículo) e índice (árbol AVL).

Autor: Franed Estiwark Asprilla Cabezas (2366399-2724)

Ejecutar:
    python main.py            -> abre la interfaz vacía
    python main.py --ejemplo  -> abre la interfaz con las tareas del enunciado
"""

import sys


def _activar_alta_resolucion() -> None:
    """En Windows evita que la ventana se vea borrosa en pantallas con escala > 100 %."""
    if sys.platform.startswith("win"):
        try:
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def main() -> None:
    try:
        import tkinter as tk
    except ImportError:
        print(
            "No se encontró Tkinter, que se necesita para la interfaz gráfica.\n"
            "  - Windows / macOS: reinstale Python desde https://www.python.org (trae Tkinter).\n"
            "  - Ubuntu / Debian: sudo apt install python3-tk\n"
            "  - Fedora:          sudo dnf install python3-tkinter\n"
            "  - macOS con Homebrew: brew install python-tk",
            file=sys.stderr,
        )
        sys.exit(1)

    _activar_alta_resolucion()

    from gui.app import AplicacionTareas

    raiz = tk.Tk()
    app = AplicacionTareas(raiz)
    if "--ejemplo" in sys.argv:
        app.cargar_ejemplo()
    raiz.mainloop()


if __name__ == "__main__":
    main()
