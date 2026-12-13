"""Pantalla para elegir el programa y la aldea que el donante quiere ayudar."""
import tkinter as tk
from tkinter import messagebox, ttk

from mysql.connector import Error

import compromiso
from conexion1 import actualizar_programa, asegurar_programas, listar_programas
from estilos import AZUL, AZUL_OSCURO, BLANCO, CELESTE, GRIS_TEXTO, PANEL, poner_logo

ALDEAS = ("Beni", "Chuquisaca", "Cochabamba", "La Paz", "Oruro",
          "Pando", "Potosí", "Santa Cruz", "Tarija")


def abrir(padre, id_donante=None):
    try:
        asegurar_programas()
        programas = listar_programas()  # lista de (id, nombre, aldea)
    except Error as error:
        messagebox.showerror("Error de base de datos", str(error), parent=padre)
        return

    ventana = tk.Toplevel(padre)
    ventana.title("Programas - Aldeas Infantiles SOS")
    ventana.geometry("950x600")
    ventana.configure(bg=BLANCO)

    # ----- lado izquierdo: lista de programas -----
    izq = tk.Frame(ventana, bg=PANEL, width=430)
    izq.pack(side="left", fill="both")

    cabecera = tk.Frame(izq, bg=PANEL)
    cabecera.pack(anchor="w", padx=20, pady=(20, 0))
    poner_logo(cabecera, 4, PANEL, side="left", padx=(0, 12))
    tk.Label(cabecera, text="ALDEAS INFANTILES\nSOS", bg=PANEL, fg=BLANCO, justify="left",
             font=("Arial", 13, "bold")).pack(side="left")
    tk.Label(izq, text="Cada programa abre\nuna nueva oportunidad", bg=PANEL, fg=BLANCO,
             font=("Arial", 20, "bold"), justify="left").pack(anchor="w", padx=20, pady=(25, 10))
    tk.Label(izq, text="¿QUÉ PROGRAMA QUIERES AYUDAR CON TU COMPROMISO?", bg=PANEL,
             font=("Arial", 10, "bold"), fg=BLANCO).pack(anchor="w", padx=20, pady=(25, 5))

    lista_frame = tk.Frame(izq, bg=PANEL)
    lista_frame.pack(fill="x")

    def dibujar_lista():
        for widget in lista_frame.winfo_children():
            widget.destroy()
        for id_programa, nombre, aldea in programas:
            tk.Label(lista_frame, text=f"{nombre} - Aldea {aldea}",
                     bg=CELESTE, fg=GRIS_TEXTO, font=("Arial", 10),
                     anchor="w", padx=10, pady=6).pack(fill="x", padx=20, pady=2)

    dibujar_lista()

    # ----- lado derecho: formulario -----
    der = tk.Frame(ventana, bg=BLANCO)
    der.pack(side="right", fill="both", expand=True, padx=25, pady=20)

    tk.Label(der, text="Programas de las aldeas", bg=BLANCO,
             font=("Arial", 16, "bold")).pack(anchor="w")
    tk.Label(der, text=f"Donante activo: ID # {id_donante}", bg="#F0F8FF", fg=AZUL_OSCURO,
             font=("Arial", 10, "bold"), padx=10, pady=5).pack(anchor="w", pady=10)

    def textos_programas():
        """Textos para el combo: '1 - Cuidado Alternativo - La Paz'."""
        textos = []
        for id_programa, nombre, aldea in programas:
            textos.append(f"{id_programa} - {nombre} - {aldea}")
        return textos

    tk.Label(der, text="1. Programa:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 2))
    combo_programa = ttk.Combobox(der, values=textos_programas(), state="readonly", width=45)
    combo_programa.pack(fill="x")

    tk.Label(der, text="2. Aldea donde se realiza:", bg=BLANCO,
             font=("Arial", 10, "bold")).pack(anchor="w", pady=(15, 2))
    combo_aldea = ttk.Combobox(der, values=ALDEAS, state="readonly", width=45)
    combo_aldea.pack(fill="x")

    def id_elegido():
        """El id es el número antes del primer ' - '."""
        return int(combo_programa.get().split(" - ")[0])

    def al_elegir_programa(_evento=None):
        """Al elegir un programa, se muestra su aldea actual."""
        for id_programa, nombre, aldea in programas:
            if id_programa == id_elegido():
                combo_aldea.set(aldea)

    combo_programa.bind("<<ComboboxSelected>>", al_elegir_programa)

    def guardar():
        if combo_programa.get() == "" or combo_aldea.get() == "":
            messagebox.showwarning("Falta dato", "Elige un programa y una aldea.", parent=ventana)
            return

        id_programa = id_elegido()
        nombre = ""
        for id_p, nombre_p, _aldea in programas:
            if id_p == id_programa:
                nombre = nombre_p

        try:
            actualizar_programa(id_programa, nombre, combo_aldea.get())
        except Error as error:
            messagebox.showerror("Error de base de datos", str(error), parent=ventana)
            return

        messagebox.showinfo("Guardado", "Programa y aldea guardados. Continuando a Compromiso...",
                            parent=ventana)
        ventana.destroy()
        compromiso.abrir(padre, id_donante=id_donante, id_programa=id_programa)

    tk.Button(der, text="GUARDAR Y CONTINUAR A COMPROMISO", bg=AZUL, fg=BLANCO,
              font=("Arial", 12, "bold"), pady=10, command=guardar).pack(fill="x", pady=25)
