import textwrap
import tkinter as tk
from tkinter import messagebox

import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from mysql.connector import Error

from conexion1 import (
    comprometido_por_mes,
    comprometido_por_programa,
    compromisos_por_estado,
    recaudado_por_mes,
    resumen_kpis,
    top_donantes,
)

AZUL = "#00A0D6"
AZUL_OSCURO = "#0B4F6C"
VERDE = "#2E9E6B"
NARANJA = "#F5A623"
ROJO = "#D9534F"
ROSADO = "#F8C8DC"
FONDO = "#F7F9FC"
BLANCO = "white"

COLORES_ESTADO = {"activo": VERDE, "pausado": NARANJA, "cancelado": ROJO}


def _sin_datos(ax):
    ax.text(0.5, 0.5, "Sin datos todavía", ha="center", va="center",
            color="#888888", fontsize=11, transform=ax.transAxes)
    ax.set_xticks([])
    ax.set_yticks([])


def _dibujar(fig):
    fig.clear()
    comp_mes = comprometido_por_mes()
    reca_mes = recaudado_por_mes()
    por_programa = comprometido_por_programa()
    por_estado = compromisos_por_estado()
    top = top_donantes(5)

    # 1. Comprometido vs recaudado por mes
    ax1 = fig.add_subplot(2, 2, 1)
    ax1.set_title("Comprometido vs. recaudado por mes (Bs.)", fontsize=10, fontweight="bold")
    d_comp = {m: float(v) for m, v in comp_mes}
    d_reca = {m: float(v) for m, v in reca_mes}
    meses = sorted(set(d_comp) | set(d_reca))[-8:]
    if meses:
        x = list(range(len(meses)))
        ax1.bar([i - 0.2 for i in x], [d_comp.get(m, 0) for m in meses], 0.4,
                label="Comprometido", color=AZUL)
        ax1.bar([i + 0.2 for i in x], [d_reca.get(m, 0) for m in meses], 0.4,
                label="Recaudado", color=VERDE)
        ax1.set_xticks(x)
        ax1.set_xticklabels(meses, rotation=30, fontsize=8)
        ax1.legend(fontsize=8)
    else:
        _sin_datos(ax1)

    # 2. Comprometido activo por programa
    ax2 = fig.add_subplot(2, 2, 2)
    ax2.set_title("Compromisos activos por programa (Bs.)", fontsize=10, fontweight="bold")
    if por_programa and any(float(v) > 0 for _, v in por_programa):
        nombres = [textwrap.fill(n, 13, break_long_words=False) for n, _ in por_programa]
        valores = [float(v) for _, v in por_programa]
        barras = ax2.bar(nombres, valores, color=[AZUL, ROSADO, VERDE, NARANJA][: len(valores)]
                         if len(valores) <= 4 else AZUL)
        ax2.bar_label(barras, fmt="%.0f", fontsize=8)
        ax2.tick_params(axis="x", labelsize=8)
    else:
        _sin_datos(ax2)

    # 3. Estado de los compromisos
    ax3 = fig.add_subplot(2, 2, 3)
    ax3.set_title("Estado de los compromisos", fontsize=10, fontweight="bold")
    if por_estado and sum(int(c) for _, c in por_estado) > 0:
        etiquetas = [e for e, _ in por_estado]
        ax3.pie([int(c) for _, c in por_estado], labels=etiquetas, autopct="%1.0f%%",
                colors=[COLORES_ESTADO.get(e, "#999999") for e in etiquetas],
                textprops={"fontsize": 9})
    else:
        _sin_datos(ax3)

    # 4. Top donantes
    ax4 = fig.add_subplot(2, 2, 4)
    ax4.set_title("Top 5 donantes (compromisos activos, Bs.)", fontsize=10, fontweight="bold")
    if top:
        nombres = [n[:18] for n, _ in top][::-1]
        valores = [float(v) for _, v in top][::-1]
        barras = ax4.barh(nombres, valores, color=AZUL_OSCURO)
        ax4.bar_label(barras, fmt="%.0f", fontsize=8, padding=2)
        ax4.tick_params(axis="y", labelsize=8)
    else:
        _sin_datos(ax4)

    fig.tight_layout(pad=2.0)


def abrir(padre, id_donante=None):
    win = tk.Toplevel(padre)
    win.title("Gráficas de donaciones - Aldeas Infantiles SOS")
    win.geometry("1120x760")
    win.configure(bg=FONDO)

    top = tk.Frame(win, bg=AZUL_OSCURO, height=55)
    top.pack(fill="x")
    tk.Label(top, text="ALDEAS INFANTILES SOS  •  ESTADO DE LAS DONACIONES", bg=AZUL_OSCURO,
             fg=BLANCO, font=("Arial", 12, "bold")).pack(side="left", padx=20, pady=14)

    kpi_frame = tk.Frame(win, bg=FONDO)
    kpi_frame.pack(fill="x", padx=15, pady=(12, 4))
    kpis = {}
    for clave, titulo, color in (
        ("donantes", "DONANTES REGISTRADOS", AZUL),
        ("activos", "COMPROMISOS ACTIVOS", VERDE),
        ("mensual", "COMPROMETIDO MENSUAL", AZUL_OSCURO),
        ("recaudado", "TOTAL RECAUDADO", "#C2185B"),
    ):
        tarjeta = tk.Frame(kpi_frame, bg=BLANCO, highlightbackground=color, highlightthickness=2)
        tarjeta.pack(side="left", fill="x", expand=True, padx=5)
        tk.Label(tarjeta, text=titulo, bg=BLANCO, fg="#666666",
                 font=("Arial", 8, "bold")).pack(pady=(8, 0))
        valor = tk.Label(tarjeta, text="-", bg=BLANCO, fg=color, font=("Arial", 17, "bold"))
        valor.pack(pady=(0, 8))
        kpis[clave] = valor

    fig = Figure(figsize=(10, 6), dpi=100, facecolor=BLANCO)
    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(6, 6))

    def actualizar():
        try:
            donantes, activos, mensual, recaudado = resumen_kpis()
            _dibujar(fig)
        except Error as err:
            messagebox.showerror("Error de base de datos", str(err), parent=win)
            return
        kpis["donantes"].config(text=str(donantes))
        kpis["activos"].config(text=str(activos))
        kpis["mensual"].config(text=f"Bs. {mensual:,.2f}")
        kpis["recaudado"].config(text=f"Bs. {recaudado:,.2f}")
        canvas.draw()

    tk.Button(win, text="🔄 Actualizar gráficas", bg=AZUL, fg=BLANCO, font=("Arial", 10, "bold"),
              relief="flat", padx=14, pady=6, command=actualizar).pack(pady=(0, 10))

    actualizar()
