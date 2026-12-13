"""Colores y funciones que usan todas las pantallas."""
import os
import tkinter as tk

AZUL = "#00A0D6"
AZUL_OSCURO = "#0B4F6C"
PANEL = "#0084B4"
CELESTE = "#E6F6FC"
FONDO = "#F7F9FC"
BLANCO = "white"
GRIS_TEXTO = "#333333"
VERDE = "#2E9E6B"
NARANJA = "#F5A623"
ROJO = "#D9534F"

COLORES_ESTADO = {"activo": VERDE, "pausado": NARANJA, "cancelado": ROJO}


def cargar_logo(reduccion=1):
    """Carga logo.png (en la misma carpeta). Si no existe devuelve None."""
    try:
        carpeta = os.path.dirname(os.path.abspath(__file__))
        imagen = tk.PhotoImage(file=os.path.join(carpeta, "logo.png"))
        if reduccion > 1:
            imagen = imagen.subsample(reduccion)
        return imagen
    except tk.TclError:
        return None


def poner_logo(contenedor, reduccion, color_fondo, **opciones_pack):
    """Muestra el logo dentro de un contenedor (si existe)."""
    logo = cargar_logo(reduccion)
    if logo:
        etiqueta = tk.Label(contenedor, image=logo, bg=color_fondo)
        etiqueta.image = logo  # guardamos la imagen para que Tkinter no la borre
        etiqueta.pack(**opciones_pack)
