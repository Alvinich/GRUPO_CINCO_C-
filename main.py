"""Panel principal. Ejecuta este archivo:  python main.py"""
import importlib
import tkinter as tk
from tkinter import messagebox

import login
from estilos import AZUL, AZUL_OSCURO, BLANCO, CELESTE, FONDO, VERDE, cargar_logo

root = tk.Tk()
root.title("Panel principal - Aldeas Infantiles SOS")
root.geometry("900x520")
root.configure(bg=FONDO)
root.resizable(False, False)
root.withdraw()  # se muestra solo después de iniciar sesión

icono = cargar_logo(8)
if icono:
    root.iconphoto(True, icono)

donante_activo_id = None  # id del donante que inició sesión


def abrir_pantalla(nombre_modulo, funcion):
    """Abre otra pantalla (otro archivo .py) pasándole el id del donante."""
    if donante_activo_id is None:
        messagebox.showwarning("Sin sesión", "Inicia sesión primero.", parent=root)
        return
    try:
        modulo = importlib.import_module(nombre_modulo)
    except ModuleNotFoundError as error:
        # error.name dice qué módulo falta
        if error.name == nombre_modulo:
            messagebox.showinfo("En construcción", "Esta pantalla todavía no está lista.", parent=root)
        else:
            messagebox.showerror(
                "Falta una librería",
                f"Falta instalar '{error.name}'.\nEjecuta: python -m pip install {error.name}",
                parent=root)
        return
    getattr(modulo, funcion)(root, id_donante=donante_activo_id)


def entrar(id_donante, nombre):
    """Se ejecuta cuando el login es correcto."""
    global donante_activo_id
    donante_activo_id = id_donante
    etiqueta_usuario.config(text=f"Usuario: {nombre} (ID #{id_donante})")
    root.deiconify()


def cerrar_sesion():
    global donante_activo_id
    donante_activo_id = None
    for ventana in root.winfo_children():
        if isinstance(ventana, tk.Toplevel):
            ventana.destroy()
    root.withdraw()
    login.abrir(root, al_ingresar=entrar, al_cerrar=root.destroy)


# ---------- Encabezado ----------
encabezado = tk.Frame(root, bg=AZUL_OSCURO)
encabezado.pack(fill="x")
if icono:
    tk.Label(encabezado, image=icono, bg=AZUL_OSCURO).pack(side="left", padx=(20, 0), pady=10)
tk.Label(encabezado, text="ALDEAS INFANTILES SOS", bg=AZUL_OSCURO, fg=BLANCO,
         font=("Arial", 13, "bold")).pack(side="left", padx=12, pady=16)
tk.Button(encabezado, text="Cerrar sesión", bg="#dc3545", fg=BLANCO, relief="flat",
          font=("Arial", 9, "bold"), padx=12, pady=4,
          command=cerrar_sesion).pack(side="right", padx=20)
etiqueta_usuario = tk.Label(encabezado, text="", bg=AZUL_OSCURO, fg=CELESTE,
                            font=("Arial", 10, "bold"))
etiqueta_usuario.pack(side="right", padx=10)

tk.Label(root, text="¿A dónde quieres ir?", bg=FONDO,
         font=("Arial", 20, "bold")).pack(anchor="w", padx=40, pady=(30, 2))
tk.Label(root, text="Elige una de las pantallas del sistema.", bg=FONDO, fg="#666666",
         font=("Arial", 11)).pack(anchor="w", padx=40, pady=(0, 20))

# ---------- Tarjetas de acceso ----------
cuerpo = tk.Frame(root, bg=FONDO)
cuerpo.pack(fill="both", expand=True, padx=30, pady=(0, 30))

# (título, descripción, color, archivo, función)
TARJETAS = (
    ("Programas y compromiso",
     "Elige un programa y una aldea, y crea tu compromiso de ayuda.",
     AZUL, "programa", "abrir"),
    ("Reportes",
     "Informe, gráficas de las donaciones y exportación a Excel.",
     "#6f42c1", "reporte", "abrir"),
    ("Mi dinero",
     "Gráficas de tus aportes y de a dónde va tu dinero.",
     VERDE, "reporte", "abrir_mi_dinero"),
)

for numero, (titulo, descripcion, color, modulo, funcion) in enumerate(TARJETAS):
    cuerpo.columnconfigure(numero, weight=1, uniform="tarjeta")
    tarjeta = tk.Frame(cuerpo, bg=BLANCO, highlightbackground=color, highlightthickness=2)
    tarjeta.grid(row=0, column=numero, sticky="nsew", padx=10)
    tk.Label(tarjeta, text=titulo, bg=BLANCO, fg=color,
             font=("Arial", 14, "bold")).pack(pady=(30, 0))
    tk.Label(tarjeta, text=descripcion, bg=BLANCO, fg="#555555", font=("Arial", 10),
             wraplength=210).pack(padx=14, pady=(8, 14), expand=True)
    tk.Button(tarjeta, text="Abrir", bg=color, fg=BLANCO, relief="flat",
              font=("Arial", 11, "bold"), pady=6, cursor="hand2",
              command=lambda m=modulo, f=funcion: abrir_pantalla(m, f)
              ).pack(fill="x", padx=20, pady=(0, 22))

login.abrir(root, al_ingresar=entrar, al_cerrar=root.destroy)
root.mainloop()
