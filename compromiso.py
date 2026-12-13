"""Pantalla para crear el compromiso de ayuda (monto, frecuencia, estado y fecha)."""
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from mysql.connector import Error
from tkcalendar import DateEntry

from conexion1 import guardar_compromiso, listar_programas
from estilos import (AZUL, AZUL_OSCURO, BLANCO, CELESTE, GRIS_TEXTO, PANEL, poner_logo)

FONDO_TARJETA = "#F0F8FF"


def buscar_nombre_programa(id_programa):
    """Busca en la base de datos el nombre y la aldea del programa."""
    try:
        for id_p, nombre, aldea in listar_programas():
            if id_p == id_programa:
                return f"{nombre} - Aldea {aldea}"
    except Error:
        pass
    return f"Programa #{id_programa}"


def abrir(padre, id_donante=None, id_programa=1):
    ventana = tk.Toplevel(padre)
    ventana.title("Crea tu Compromiso - Aldeas Infantiles SOS")
    ventana.geometry("950x610")
    ventana.configure(bg=BLANCO)

    nombre_programa = buscar_nombre_programa(int(id_programa))

    # ----- lado izquierdo -----
    izq = tk.Frame(ventana, bg=PANEL, width=410)
    izq.pack(side="left", fill="both")
    izq.pack_propagate(False)

    cabecera = tk.Frame(izq, bg=PANEL)
    cabecera.pack(anchor="w", padx=20, pady=(20, 0))
    poner_logo(cabecera, 4, PANEL, side="left", padx=(0, 12))
    tk.Label(cabecera, text="ALDEAS INFANTILES\nSOS", bg=PANEL, fg=BLANCO, justify="left",
             font=("Arial", 13, "bold")).pack(side="left")
    tk.Label(izq, text="Tu compromiso cambia\nuna vida para siempre", bg=PANEL, fg=BLANCO,
             font=("Arial", 19, "bold"), justify="left").pack(anchor="w", padx=20, pady=(20, 10))
    tk.Label(izq, text="Con un compromiso mensual ayudas a que niñas y niños crezcan "
                       "en una familia amorosa, con educación, salud y alimentación.",
             bg=PANEL, fg=CELESTE, font=("Arial", 10), justify="left",
             wraplength=370).pack(anchor="w", padx=20)

    # ----- lado derecho -----
    der = tk.Frame(ventana, bg=BLANCO)
    der.pack(side="right", fill="both", expand=True, padx=25, pady=15)

    tk.Label(der, text="Crea tu compromiso de ayuda", bg=BLANCO,
             font=("Arial", 16, "bold")).pack(anchor="w")

    # Tarjeta con el programa elegido y el id del donante (no se puede cambiar)
    tarjeta = tk.Frame(der, bg=FONDO_TARJETA, highlightbackground=AZUL, highlightthickness=1)
    tarjeta.pack(fill="x", pady=12, ipady=6, ipadx=10)
    tk.Label(tarjeta, text="PROGRAMA Y ALDEA ELEGIDA:", bg=FONDO_TARJETA, fg=AZUL_OSCURO,
             font=("Arial", 8, "bold")).pack(anchor="w", padx=10)
    tk.Label(tarjeta, text=nombre_programa, bg=FONDO_TARJETA, fg=GRIS_TEXTO,
             font=("Arial", 11, "bold")).pack(anchor="w", padx=10)
    tk.Label(tarjeta, text=f"ID DONANTE: # {id_donante}", bg=FONDO_TARJETA, fg=AZUL_OSCURO,
             font=("Arial", 9, "bold")).pack(anchor="w", padx=10)

    # 1. Monto
    tk.Label(der, text="1. Elige tu monto:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w")
    monto_var = tk.StringVar(value="2000")
    frame_montos = tk.Frame(der, bg=BLANCO)
    frame_montos.pack(fill="x", pady=4)

    def actualizar_otro():
        """Solo se puede escribir en el cuadro si elige 'Otro'."""
        if monto_var.get() == "Otro":
            entry_otro.config(state="normal")
            entry_otro.focus()
        else:
            entry_otro.delete(0, tk.END)
            entry_otro.config(state="disabled")

    for valor, texto in (("2000", "Bs. 2000"), ("1000", "Bs. 1000"), ("500", "Bs. 500"), ("Otro", "Otro")):
        tk.Radiobutton(frame_montos, text=texto, variable=monto_var, value=valor, bg=BLANCO,
                       font=("Arial", 10, "bold"), command=actualizar_otro).pack(side="left", padx=8)

    tk.Label(der, text="Otro monto en Bs. (si elegiste Otro):", bg=BLANCO,
             font=("Arial", 10)).pack(anchor="w", pady=(6, 2))
    entry_otro = tk.Entry(der, font=("Arial", 11), state="disabled")
    entry_otro.pack(fill="x", ipady=3)

    # 2. Frecuencia y 3. Estado
    tk.Label(der, text="2. Frecuencia:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 0))
    combo_frecuencia = ttk.Combobox(der, values=["mensual", "unico", "anual"], state="readonly")
    combo_frecuencia.pack(fill="x")
    combo_frecuencia.current(0)

    tk.Label(der, text="3. Estado:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 0))
    combo_estado = ttk.Combobox(der, values=["activo", "pausado", "cancelado"], state="readonly")
    combo_estado.pack(fill="x")
    combo_estado.current(0)

    # 4. Fecha (desde mañana)
    tk.Label(der, text="4. Fecha de inicio (desde mañana):", bg=BLANCO,
             font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 3))
    manana = date.today() + timedelta(days=1)
    calendario = DateEntry(der, width=25, background=AZUL, foreground=BLANCO,
                           date_pattern="dd/mm/yyyy", mindate=manana,
                           year=manana.year, month=manana.month, day=manana.day,
                           font=("Arial", 11, "bold"))
    calendario.bind("<Key>", lambda _evento: "break")  # no se puede escribir a mano
    calendario.pack(anchor="w", ipady=4)

    def crear_compromiso():
        # 1. Leer el monto
        if monto_var.get() == "Otro":
            texto_monto = entry_otro.get().strip()
        else:
            texto_monto = monto_var.get()

        if texto_monto == "":
            messagebox.showwarning("Falta monto", "Ingresa un monto en Bs.", parent=ventana)
            return

        # 2. Revisar que sea un número mayor a 0
        try:
            monto = float(texto_monto)
        except ValueError:
            messagebox.showwarning("Monto inválido", "El monto debe ser un número.", parent=ventana)
            return
        if monto <= 0:
            messagebox.showwarning("Monto inválido", "El monto debe ser mayor a 0.", parent=ventana)
            return

        # 3. Revisar la fecha
        fecha = calendario.get_date()
        if fecha <= date.today():
            messagebox.showwarning("Fecha inválida", "Elige una fecha posterior a hoy.", parent=ventana)
            return

        # 4. Guardar
        try:
            guardar_compromiso(int(id_donante), int(id_programa), monto,
                               combo_frecuencia.get(), fecha.strftime("%Y-%m-%d"),
                               combo_estado.get())
        except Error as error:
            messagebox.showerror("Error de base de datos", str(error), parent=ventana)
            return

        messagebox.showinfo("Compromiso creado",
                            f"Programa: {nombre_programa}\nMonto: Bs. {monto:.2f}\n"
                            f"Fecha inicio: {calendario.get()}", parent=ventana)
        ventana.destroy()

    tk.Button(der, text="CREAR MI COMPROMISO", bg=AZUL, fg=BLANCO, font=("Arial", 12, "bold"),
              pady=10, command=crear_compromiso).pack(fill="x", pady=(18, 6))
    tk.Label(der, text="Puedes pausar o cancelar tu compromiso cuando quieras.",
             bg=BLANCO, fg="#999999", font=("Arial", 9)).pack()
