"""Gráficas: panel general de donaciones y gráficas personales de un donante."""
import textwrap
import tkinter as tk
from tkinter import messagebox

import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from mysql.connector import Error

from conexion1 import (comprometido_por_mes, comprometido_por_programa, compromisos_por_estado,
                       recaudado_por_mes, resumen_kpis, top_donantes)
from estilos import (AZUL, AZUL_OSCURO, BLANCO, COLORES_ESTADO, FONDO, NARANJA, ROJO, VERDE)

COLORES_PROGRAMAS = [AZUL, "#F8C8DC", VERDE, NARANJA, AZUL_OSCURO]


def sin_datos(ejes):
    """Mensaje que se muestra cuando una gráfica no tiene datos."""
    ejes.text(0.5, 0.5, "Sin datos todavía", ha="center", va="center",
              color="#888888", fontsize=11, transform=ejes.transAxes)
    ejes.set_xticks([])
    ejes.set_yticks([])


# =====================================================================
#  Gráficas GENERALES (todos los donantes)
# =====================================================================
def dibujar_general(fig):
    fig.clear()

    # 1. Comprometido vs recaudado por mes (barras dobles)
    g1 = fig.add_subplot(2, 2, 1)
    g1.set_title("Comprometido vs. recaudado por mes (Bs.)", fontsize=10, fontweight="bold")
    comprometido = {mes: float(valor) for mes, valor in comprometido_por_mes()}
    recaudado = {mes: float(valor) for mes, valor in recaudado_por_mes()}
    meses = sorted(set(comprometido) | set(recaudado))[-8:]  # últimos 8 meses
    if meses:
        posiciones = list(range(len(meses)))
        g1.bar([x - 0.2 for x in posiciones], [comprometido.get(m, 0) for m in meses],
               0.4, label="Comprometido", color=AZUL)
        g1.bar([x + 0.2 for x in posiciones], [recaudado.get(m, 0) for m in meses],
               0.4, label="Recaudado", color=VERDE)
        g1.set_xticks(posiciones)
        g1.set_xticklabels(meses, rotation=30, fontsize=8)
        g1.legend(fontsize=8)
    else:
        sin_datos(g1)

    # 2. Compromisos activos por programa
    g2 = fig.add_subplot(2, 2, 2)
    g2.set_title("Compromisos activos por programa (Bs.)", fontsize=10, fontweight="bold")
    por_programa = comprometido_por_programa()
    valores = [float(valor) for _nombre, valor in por_programa]
    if sum(valores) > 0:
        nombres = [textwrap.fill(nombre, 13) for nombre, _valor in por_programa]
        barras = g2.bar(nombres, valores, color=COLORES_PROGRAMAS[:len(valores)])
        g2.bar_label(barras, fmt="%.0f", fontsize=8)
        g2.tick_params(axis="x", labelsize=8)
    else:
        sin_datos(g2)

    # 3. Estado de los compromisos (torta)
    g3 = fig.add_subplot(2, 2, 3)
    g3.set_title("Estado de los compromisos", fontsize=10, fontweight="bold")
    por_estado = compromisos_por_estado()
    if por_estado:
        estados = [estado for estado, _cantidad in por_estado]
        cantidades = [int(cantidad) for _estado, cantidad in por_estado]
        colores = [COLORES_ESTADO.get(estado, "#999999") for estado in estados]
        g3.pie(cantidades, labels=estados, autopct="%1.0f%%", colors=colores,
               textprops={"fontsize": 9})
    else:
        sin_datos(g3)

    # 4. Top 5 donantes (barras horizontales)
    g4 = fig.add_subplot(2, 2, 4)
    g4.set_title("Top 5 donantes (compromisos activos, Bs.)", fontsize=10, fontweight="bold")
    top = top_donantes(5)
    if top:
        nombres = [nombre[:18] for nombre, _valor in top][::-1]  # [::-1] invierte la lista
        valores = [float(valor) for _nombre, valor in top][::-1]
        barras = g4.barh(nombres, valores, color=AZUL_OSCURO)
        g4.bar_label(barras, fmt="%.0f", fontsize=8, padding=2)
        g4.tick_params(axis="y", labelsize=8)
    else:
        sin_datos(g4)

    fig.tight_layout(pad=2.0)


def abrir(padre, id_donante=None):
    ventana = tk.Toplevel(padre)
    ventana.title("Gráficas de donaciones - Aldeas Infantiles SOS")
    ventana.geometry("1120x760")
    ventana.configure(bg=FONDO)

    barra = tk.Frame(ventana, bg=AZUL_OSCURO, height=55)
    barra.pack(fill="x")
    tk.Label(barra, text="ALDEAS INFANTILES SOS  •  ESTADO DE LAS DONACIONES", bg=AZUL_OSCURO,
             fg=BLANCO, font=("Arial", 12, "bold")).pack(side="left", padx=20, pady=14)

    # Cuatro tarjetas con números (KPIs)
    fila_kpis = tk.Frame(ventana, bg=FONDO)
    fila_kpis.pack(fill="x", padx=15, pady=(12, 4))
    valores_kpi = {}
    tarjetas = (("donantes", "DONANTES REGISTRADOS", AZUL),
                ("activos", "COMPROMISOS ACTIVOS", VERDE),
                ("mensual", "COMPROMETIDO MENSUAL", AZUL_OSCURO),
                ("recaudado", "TOTAL RECAUDADO", "#C2185B"))
    for clave, titulo, color in tarjetas:
        tarjeta = tk.Frame(fila_kpis, bg=BLANCO, highlightbackground=color, highlightthickness=2)
        tarjeta.pack(side="left", fill="x", expand=True, padx=5)
        tk.Label(tarjeta, text=titulo, bg=BLANCO, fg="#666666",
                 font=("Arial", 8, "bold")).pack(pady=(8, 0))
        etiqueta = tk.Label(tarjeta, text="-", bg=BLANCO, fg=color, font=("Arial", 17, "bold"))
        etiqueta.pack(pady=(0, 8))
        valores_kpi[clave] = etiqueta

    fig = Figure(figsize=(10, 6), dpi=100, facecolor=BLANCO)
    lienzo = FigureCanvasTkAgg(fig, master=ventana)
    lienzo.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=6)

    def actualizar():
        try:
            donantes, activos, mensual, recaudado = resumen_kpis()
            dibujar_general(fig)
        except Error as error:
            messagebox.showerror("Error de base de datos", str(error), parent=ventana)
            return
        valores_kpi["donantes"].config(text=str(donantes))
        valores_kpi["activos"].config(text=str(activos))
        valores_kpi["mensual"].config(text=f"Bs. {mensual:,.2f}")
        valores_kpi["recaudado"].config(text=f"Bs. {recaudado:,.2f}")
        lienzo.draw()

    tk.Button(ventana, text="Actualizar gráficas", bg=AZUL, fg=BLANCO, font=("Arial", 10, "bold"),
              relief="flat", padx=14, pady=6, command=actualizar).pack(pady=(0, 10))
    actualizar()


# =====================================================================
#  Gráficas PERSONALES (un solo donante)
# =====================================================================
def dibujar_donante(fig, compromisos, pagos):
    """
    compromisos: (id_compromiso, id_programa, programa, aldea, monto, frecuencia, estado)
    pagos:       (id_pago, id_compromiso, monto, fecha, estado)
    """
    fig.clear()

    # Solo los compromisos activos cuentan como "comprometido"
    activos = [c for c in compromisos if c[6] == "activo"]
    base = 0.0
    for c in activos:
        base = base + float(c[4])
    base = round(base, 2)

    # 1. ¿A qué programa va mi dinero? (torta)
    g1 = fig.add_subplot(2, 2, 1)
    g1.set_title("¿A qué programa va tu dinero? (Bs.)", fontsize=10, fontweight="bold")
    por_programa = {}
    for c in activos:
        etiqueta = textwrap.fill(f"{c[2]} - {c[3]}", 20)
        por_programa[etiqueta] = por_programa.get(etiqueta, 0) + float(c[4])
    if por_programa:
        g1.pie(list(por_programa.values()), labels=list(por_programa.keys()),
               autopct="%1.0f%%", textprops={"fontsize": 7})
    else:
        sin_datos(g1)

    # 2. ¿En qué se usa? (50% / 30% / 20%)
    g2 = fig.add_subplot(2, 2, 2)
    g2.set_title(f"¿En qué se usa? (base Bs. {base:.2f})", fontsize=10, fontweight="bold")
    if base > 0:
        valores = [round(base * 0.50, 2), round(base * 0.30, 2), round(base * 0.20, 2)]
        etiquetas = ["Alimentación\n50%", "Educación\n30%", "Salud\n20%"]
        barras = g2.bar(etiquetas, valores, color=[VERDE, AZUL, NARANJA])
        g2.bar_label(barras, fmt="%.2f", fontsize=8)
        g2.tick_params(axis="x", labelsize=8)
    else:
        sin_datos(g2)

    # 3. Comprometido vs pagado
    g3 = fig.add_subplot(2, 2, 3)
    g3.set_title("Comprometido vs. pagado (Bs.)", fontsize=10, fontweight="bold")
    suma = {"exitoso": 0.0, "pendiente": 0.0, "fallido": 0.0}
    for pago in pagos:
        suma[pago[4]] = suma[pago[4]] + float(pago[2])
    if base > 0 or sum(suma.values()) > 0:
        etiquetas = ["Comprometido\n(activos)", "Pagado", "Pendiente", "Fallido"]
        valores = [base, suma["exitoso"], suma["pendiente"], suma["fallido"]]
        barras = g3.bar(etiquetas, valores, color=[AZUL, VERDE, NARANJA, ROJO])
        g3.bar_label(barras, fmt="%.2f", fontsize=8)
        g3.tick_params(axis="x", labelsize=8)
    else:
        sin_datos(g3)

    # 4. Estado de mis compromisos (torta)
    g4 = fig.add_subplot(2, 2, 4)
    g4.set_title("Estado de tus compromisos", fontsize=10, fontweight="bold")
    conteo = {}
    for c in compromisos:
        conteo[c[6]] = conteo.get(c[6], 0) + 1
    if conteo:
        colores = [COLORES_ESTADO.get(estado, "#999999") for estado in conteo]
        g4.pie(list(conteo.values()), labels=list(conteo.keys()), autopct="%1.0f%%",
               colors=colores, textprops={"fontsize": 9})
    else:
        sin_datos(g4)

    fig.tight_layout(pad=2.0)
