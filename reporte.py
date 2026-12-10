import textwrap
import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from mysql.connector import Error

from login import cargar_logo
from conexion1 import (
    comprometido_por_mes,
    comprometido_por_programa,
    compromisos_por_estado,
    recaudado_por_mes,
    resumen_kpis,
    top_donantes,
    guardar_reporte,
    listar_donantes,
    listar_donantes_por_programa,
    listar_programas,
    listar_reportes_donante,
    obtener_resumen_donante,
)

AZUL = "#00A0D6"
AZUL_OSCURO = "#0B4F6C"
VERDE = "#2E9E6B"
CELESTE = "#BFE9F7"
FONDO = "#F7F9FC"
BLANCO = "white"


def calcular_matrices(filas_donantes, pagos_donante):
    # 1. Matriz trimestral: cada fila es un donante (Mes 1, Mes 2, Mes 3)
    matriz = []
    etiquetas = []
    activos = pausados = cancelados = 0

    for did, nombre, depto, aldea, monto, freq, estado in filas_donantes:
        m = float(monto)
        etiquetas.append((did, nombre, depto, aldea, m, freq, estado))
        if estado == "activo":
            activos += 1
            fila = (m, 0.0, 0.0) if freq == "unico" else (m, m, m)
        elif estado == "pausado":
            pausados += 1
            fila = (m, 0.0, 0.0)
        else:
            cancelados += 1
            fila = (0.0, 0.0, 0.0)
        matriz.append(fila)

    tot_filas = tuple(round(sum(f), 2) for f in matriz)
    if matriz:
        m1 = round(sum(f[0] for f in matriz), 2)
        m2 = round(sum(f[1] for f in matriz), 2)
        m3 = round(sum(f[2] for f in matriz), 2)
    else:
        m1 = m2 = m3 = 0.0
    tot_trimestre = round(m1 + m2 + m3, 2)

    # 2. Distribución del gasto (50% Alimentación, 30% Educación, 20% Salud)
    gasto_alim = round(m1 * 0.50, 2)
    gasto_educ = round(m1 * 0.30, 2)
    gasto_salu = round(m1 * 0.20, 2)

    # 3. Cadena de Márkov (proyección a 1 y 6 meses)
    total_p = len(filas_donantes)
    if total_p > 0:
        v_act = round(activos * 100 / total_p, 2)
        v_pau = round(pausados * 100 / total_p, 2)
        v_can = round(cancelados * 100 / total_p, 2)
    else:
        v_act, v_pau, v_can = 0.0, 0.0, 100.0

    a, p, c = v_act, v_pau, v_can
    m1_markov = (a, p, c)
    for mes in range(1, 7):
        na = round(a * 0.85 + p * 0.30, 2)
        np = round(a * 0.10 + p * 0.50, 2)
        nc = round(a * 0.05 + p * 0.20 + c * 1.00, 2)
        a, p, c = na, np, nc
        if mes == 1:
            m1_markov = (a, p, c)
    m6_markov = (a, p, c)

    # 4. Conciliación (Comprometido mensual vs Pagos exitosos)
    pagado = round(sum(float(pm) for _, _, pm, _, est in pagos_donante if est == "exitoso"), 2)
    diferencia = round(m1 - pagado, 2)

    return {
        "etiquetas": etiquetas,
        "matriz": matriz,
        "tot_filas": tot_filas,
        "tot_meses": (m1, m2, m3),
        "tot_trimestre": tot_trimestre,
        "gastos": (gasto_alim, gasto_educ, gasto_salu),
        "conteo": (activos, pausados, cancelados),
        "v_inicial": (v_act, v_pau, v_can),
        "m1_markov": m1_markov,
        "m6_markov": m6_markov,
        "pagado": pagado,
        "diferencia": diferencia,
    }


def exportar_excel(ruta, titulo, fecha, nota, res):
    """Guarda el informe calculado en un archivo .xlsx con una hoja por sección."""
    wb = Workbook()
    cab_fill = PatternFill("solid", fgColor="0B4F6C")
    cab_font = Font(bold=True, color="FFFFFF")
    negrita = Font(bold=True)
    moneda = '"Bs." #,##0.00'

    def encabezado(ws, fila, textos):
        for col, t in enumerate(textos, 1):
            c = ws.cell(row=fila, column=col, value=t)
            c.fill, c.font = cab_fill, cab_font
            c.alignment = Alignment(horizontal="center")

    def ajustar(ws):
        for col in ws.columns:
            largo = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(largo + 3, 12), 55)

    # Hoja 1: Resumen
    ws = wb.active
    ws.title = "Resumen"
    ws["A1"], ws["A1"].font = "ALDEAS INFANTILES SOS - REPORTE", Font(bold=True, size=14)
    ws["A2"], ws["B2"] = "Programa / Aldea", titulo
    ws["A3"], ws["B3"] = "Fecha", fecha
    ws["A4"], ws["B4"] = "Observaciones", nota
    for f in (2, 3, 4):
        ws.cell(row=f, column=1).font = negrita
    ws["A6"], ws["A6"].font = "Conciliación (A - B)", Font(bold=True, size=12)
    ws["A7"], ws["B7"] = "Comprometido mensual (A)", res["tot_meses"][0]
    ws["A8"], ws["B8"] = "Pagos exitosos (B)", res["pagado"]
    ws["A9"], ws["B9"] = "Diferencia (A - B)", "=B7-B8"
    ws["C9"] = '=IF(B9=0,"CUADRADO","PENDIENTE DE COBRO")'
    for f in (7, 8, 9):
        ws.cell(row=f, column=2).number_format = moneda
    ajustar(ws)

    # Hoja 2: Donantes de la aldea
    ws = wb.create_sheet("Donantes")
    encabezado(ws, 1, ["ID", "Nombre", "Departamento", "Aldea", "Monto (Bs.)", "Frecuencia", "Estado"])
    for fila, (did, nombre, depto, aldea, monto, freq, estado) in enumerate(res["etiquetas"], 2):
        for col, v in enumerate((did, nombre, depto, aldea, monto, freq, estado.upper()), 1):
            ws.cell(row=fila, column=col, value=v)
        ws.cell(row=fila, column=5).number_format = moneda
    ajustar(ws)

    # Hoja 3: Matriz trimestral (totales con fórmulas)
    ws = wb.create_sheet("Matriz trimestral")
    encabezado(ws, 1, ["Donante", "Mes 1", "Mes 2", "Mes 3", "Total"])
    n = len(res["matriz"])
    for i, ((did, nombre, *_), (f1, f2, f3)) in enumerate(zip(res["etiquetas"], res["matriz"]), 2):
        ws.cell(row=i, column=1, value=f"#{did} {nombre}")
        for col, v in enumerate((f1, f2, f3), 2):
            ws.cell(row=i, column=col, value=v).number_format = moneda
        ws.cell(row=i, column=5, value=f"=SUM(B{i}:D{i})").number_format = moneda
    fin = n + 2
    ws.cell(row=fin, column=1, value="TOTAL").font = negrita
    for col in range(2, 6):
        letra = get_column_letter(col)
        c = ws.cell(row=fin, column=col, value=f"=SUM({letra}2:{letra}{fin - 1})" if n else 0)
        c.font, c.number_format = negrita, moneda
    ajustar(ws)

    # Hoja 4: Distribución del gasto (porcentajes sobre el total del mes 1)
    ws = wb.create_sheet("Gasto social")
    encabezado(ws, 1, ["Rubro", "Porcentaje", "Monto (Bs.)"])
    ws["E1"], ws["F1"] = "Base Mes 1", res["tot_meses"][0]
    ws["F1"].number_format = moneda
    for fila, (rubro, pct) in enumerate((("Alimentación", 0.50), ("Educación", 0.30), ("Salud", 0.20)), 2):
        ws.cell(row=fila, column=1, value=rubro)
        ws.cell(row=fila, column=2, value=pct).number_format = "0%"
        ws.cell(row=fila, column=3, value=f"=B{fila}*$F$1").number_format = moneda
    ajustar(ws)

    # Hoja 5: Cadena de Márkov
    ws = wb.create_sheet("Markov")
    encabezado(ws, 1, ["Momento", "Activos (%)", "Pausados (%)", "Cancelados (%)"])
    for fila, (nom, v) in enumerate((("Inicial", res["v_inicial"]), ("Mes 1", res["m1_markov"]),
                                      ("Mes 6", res["m6_markov"])), 2):
        ws.cell(row=fila, column=1, value=nom)
        for col, val in enumerate(v, 2):
            ws.cell(row=fila, column=col, value=val)
    ws["A6"] = "Conteo real"
    for col, val in enumerate(res["conteo"], 2):
        ws.cell(row=6, column=col, value=val)
    ajustar(ws)

    wb.save(ruta)


COLORES_ESTADO = {"activo": "#2E9E6B", "pausado": "#F5A623", "cancelado": "#D9534F"}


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
        barras = ax2.bar(nombres, valores, color=[AZUL, CELESTE, VERDE, "#F5A623"][: len(valores)]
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


def _dibujar_donante(fig, compromisos, pagos):
    """Gráficas personales: a dónde va el dinero de UN donante."""
    fig.clear()
    activos = [c for c in compromisos if c[6] == "activo"]
    base = round(sum(float(c[4]) for c in activos), 2)

    # 1. Dónde va tu dinero: por programa/aldea
    ax1 = fig.add_subplot(2, 2, 1)
    ax1.set_title("¿A qué programa va tu dinero? (Bs.)", fontsize=10, fontweight="bold")
    por_prog = {}
    for _cid, _pid, nombre, aldea, monto, _freq, _est in activos:
        clave = textwrap.fill(f"{nombre} - {aldea or 'sin aldea'}", 20, break_long_words=False)
        por_prog[clave] = por_prog.get(clave, 0) + float(monto)
    if por_prog:
        ax1.pie(list(por_prog.values()), labels=list(por_prog.keys()), autopct="%1.0f%%",
                colors=[AZUL, CELESTE, VERDE, "#F5A623", AZUL_OSCURO][: len(por_prog)]
                if len(por_prog) <= 5 else None, textprops={"fontsize": 7})
    else:
        _sin_datos(ax1)

    # 2. En qué se usa (50 / 30 / 20)
    ax2 = fig.add_subplot(2, 2, 2)
    ax2.set_title(f"¿En qué se usa? (base Bs. {base:.2f})", fontsize=10, fontweight="bold")
    if base > 0:
        valores = [round(base * 0.50, 2), round(base * 0.30, 2), round(base * 0.20, 2)]
        barras = ax2.bar(["Alimentación\n50%", "Educación\n30%", "Salud\n20%"], valores,
                         color=[VERDE, AZUL, "#F5A623"])
        ax2.bar_label(barras, fmt="%.2f", fontsize=8)
        ax2.tick_params(axis="x", labelsize=8)
    else:
        _sin_datos(ax2)

    # 3. Comprometido vs. pagado
    ax3 = fig.add_subplot(2, 2, 3)
    ax3.set_title("Comprometido vs. pagado (Bs.)", fontsize=10, fontweight="bold")
    suma = {"exitoso": 0.0, "pendiente": 0.0, "fallido": 0.0}
    for _pid, _cid, monto, _fecha, estado in pagos:
        suma[estado] = suma.get(estado, 0.0) + float(monto)
    if base > 0 or any(suma.values()):
        etiquetas = ["Comprometido\n(activos)", "Pagado", "Pendiente", "Fallido"]
        valores = [base, suma["exitoso"], suma["pendiente"], suma["fallido"]]
        barras = ax3.bar(etiquetas, valores, color=[AZUL, VERDE, "#F5A623", "#D9534F"])
        ax3.bar_label(barras, fmt="%.2f", fontsize=8)
        ax3.tick_params(axis="x", labelsize=8)
    else:
        _sin_datos(ax3)

    # 4. Estado de sus compromisos
    ax4 = fig.add_subplot(2, 2, 4)
    ax4.set_title("Estado de tus compromisos", fontsize=10, fontweight="bold")
    conteo = {}
    for c in compromisos:
        conteo[c[6]] = conteo.get(c[6], 0) + 1
    if conteo:
        ax4.pie(list(conteo.values()), labels=list(conteo.keys()), autopct="%1.0f%%",
                colors=[COLORES_ESTADO.get(e, "#999999") for e in conteo],
                textprops={"fontsize": 9})
    else:
        _sin_datos(ax4)

    fig.tight_layout(pad=2.0)


def abrir_mi_dinero(padre, id_donante=None):
    """Ventana con las gráficas personales del donante y a dónde va su dinero."""
    if id_donante is None or not str(id_donante).isdigit():
        messagebox.showwarning("Aviso", "Inicia sesión primero.", parent=padre)
        return
    id_donante = int(id_donante)
    try:
        donantes = listar_donantes("")
        compromisos, pagos = obtener_resumen_donante(id_donante)
    except Error as err:
        messagebox.showerror("Error BD", str(err), parent=padre)
        return
    nombre = next((n for i, n, _e, _d in donantes if i == id_donante), f"#{id_donante}")

    win = tk.Toplevel(padre)
    win.title(f"Mi dinero - {nombre}")
    win.geometry("1000x760")
    win.configure(bg=FONDO)

    top = tk.Frame(win, bg=AZUL_OSCURO, height=55)
    top.pack(fill="x")
    _logo = cargar_logo(8)
    if _logo:
        _etq = tk.Label(top, image=_logo, bg=AZUL_OSCURO)
        _etq.image = _logo
        _etq.pack(side="left", padx=(15, 0), pady=6)
    tk.Label(top, text="ALDEAS INFANTILES SOS  •  ¿DÓNDE VA MI DINERO?", bg=AZUL_OSCURO,
             fg=BLANCO, font=("Arial", 12, "bold")).pack(side="left", padx=20, pady=14)
    tk.Label(top, text=f"{nombre} (#{id_donante})", bg=AZUL_OSCURO, fg=CELESTE,
             font=("Arial", 10, "bold")).pack(side="right", padx=20)

    activos = [c for c in compromisos if c[6] == "activo"]
    total_act = sum(float(c[4]) for c in activos)
    pagado = sum(float(p[2]) for p in pagos if p[4] == "exitoso")
    programas = len({c[1] for c in activos})
    tk.Label(win, bg=FONDO, fg=AZUL_OSCURO, font=("Arial", 10, "bold"),
             text=f"Compromisos activos: {len(activos)}  |  Programas que apoyas: {programas}  |  "
                  f"Comprometido: Bs. {total_act:,.2f}  |  Pagado: Bs. {pagado:,.2f}"
             ).pack(anchor="w", padx=20, pady=(10, 0))

    fig = Figure(figsize=(9, 5.4), dpi=100, facecolor=BLANCO)
    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=8)
    _dibujar_donante(fig, compromisos, pagos)
    canvas.draw()

    cols = ("programa", "aldea", "monto", "frecuencia", "estado")
    tabla = ttk.Treeview(win, columns=cols, show="headings", height=4)
    for col, titulo, ancho in (("programa", "Programa", 260), ("aldea", "Aldea", 160),
                               ("monto", "Monto (Bs.)", 110), ("frecuencia", "Frecuencia", 110),
                               ("estado", "Estado", 110)):
        tabla.heading(col, text=titulo)
        tabla.column(col, width=ancho, anchor="w")
    for _cid, _pid, nom, ald, monto, freq, est in compromisos:
        tabla.insert("", "end", values=(nom, ald or "sin aldea", f"{float(monto):.2f}", freq, est))
    tabla.pack(fill="x", padx=15, pady=(0, 15))


def abrir(padre, id_donante=None):
    if id_donante is None or not str(id_donante).isdigit():
        messagebox.showwarning("Aviso", "Registra o selecciona un donante primero.", parent=padre)
        return

    id_donante = int(id_donante)

    try:
        donantes = listar_donantes("")
        programas_db = listar_programas()
        compromisos_don, pagos_don = obtener_resumen_donante(id_donante)
        historial = listar_reportes_donante(id_donante)
    except Error as err:
        messagebox.showerror("Error BD", str(err), parent=padre)
        return

    donante_actual = next(((i, n, e, d) for i, n, e, d in donantes if i == id_donante), None)
    if not donante_actual:
        messagebox.showerror("Error", "Donante no encontrado en la base de datos.", parent=padre)
        return

    _, nom_don, mail_don, dep_don = donante_actual

    win = tk.Toplevel(padre)
    win.title(f"Reportes - {nom_don} (ID #{id_donante})")
    win.geometry("1200x700")
    win.configure(bg=FONDO)

    top = tk.Frame(win, bg=AZUL_OSCURO, height=55)
    top.pack(fill="x")
    _logo = cargar_logo(8)
    if _logo:
        _etq = tk.Label(top, image=_logo, bg=AZUL_OSCURO)
        _etq.image = _logo
        _etq.pack(side="left", padx=(15, 0), pady=6)
    tk.Label(top, text="ALDEAS INFANTILES SOS  •  SISTEMA DE REPORTES", bg=AZUL_OSCURO,
             fg=BLANCO, font=("Arial", 12, "bold")).pack(side="left", padx=20, pady=14)
    tk.Label(top, text=f"Donante verificado: {nom_don} (#{id_donante})", bg=AZUL_OSCURO,
             fg=CELESTE, font=("Arial", 10, "bold")).pack(side="right", padx=20)

    izq = tk.Frame(win, bg=BLANCO, width=385)
    izq.pack(side="left", fill="y", padx=15, pady=15)
    izq.pack_propagate(False)

    tk.Label(izq, text="📄 Nuevo Reporte", bg=BLANCO, font=("Arial", 15, "bold")).pack(anchor="w", padx=15, pady=(12, 2))
    tk.Label(izq, text="Selecciona una aldea para calcular sus matrices", bg=BLANCO, fg="#666666", font=("Arial", 9)).pack(anchor="w", padx=15)

    card = tk.Frame(izq, bg="#F0F8FF", highlightbackground=AZUL, highlightthickness=1)
    card.pack(fill="x", padx=15, pady=10, ipady=5, ipadx=8)
    tk.Label(card, text=f"ID Donante: #{id_donante} | Ciudad: {dep_don or 'No indicada'}", bg="#F0F8FF", fg=AZUL_OSCURO, font=("Arial", 9, "bold")).pack(anchor="w", padx=5)
    tk.Label(card, text=f"Nombre: {nom_don}", bg="#F0F8FF", font=("Arial", 9)).pack(anchor="w", padx=5)
    tk.Label(card, text=f"Correo: {mail_don}", bg="#F0F8FF", fg="#444444", font=("Arial", 8)).pack(anchor="w", padx=5)

    opciones_prog = [f"{pid} - {nom} - Aldea {ald or 'sin aldea'}" for pid, nom, ald in programas_db]
    tk.Label(izq, text="Programa / Aldea (4 opciones):", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(6, 2))
    combo_prog = ttk.Combobox(izq, values=opciones_prog, state="readonly", width=38)
    combo_prog.pack(padx=15, fill="x")
    if opciones_prog:
        combo_prog.current(0)

    if compromisos_don:
        _, pid_reciente, *_ = next(iter(compromisos_don))
        for idx, txt in enumerate(opciones_prog):
            if txt.startswith(f"{pid_reciente} - "):
                combo_prog.current(idx)
                break

    hoy = date.today()
    tk.Label(izq, text="Fecha:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(10, 2))
    ent_fecha = tk.Entry(izq, font=("Arial", 10), bg="#f0f0f0")
    ent_fecha.insert(0, hoy.strftime("%d/%m/%Y"))
    ent_fecha.config(state="readonly")
    ent_fecha.pack(padx=15, fill="x", ipady=3)

    tk.Label(izq, text="Observaciones:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(10, 2))
    txt_obs = tk.Text(izq, height=4, font=("Arial", 10))
    txt_obs.pack(padx=15, fill="x")
    txt_obs.insert("1.0", f"Reporte matricial generado por {nom_don}.")

    der = tk.Frame(win, bg=FONDO)
    der.pack(side="right", fill="both", expand=True, padx=15, pady=15)
    tk.Label(der, text="📊 Resultado del Informe Matemático", bg=FONDO, font=("Arial", 14, "bold")).pack(anchor="w")
    tk.Label(der, text="Tus donaciones por aldea: matriz trimestral, gastos, Márkov y conciliación.", bg=FONDO, fg="#666666", font=("Arial", 9)).pack(anchor="w", pady=(0, 8))

    pestanas = ttk.Notebook(der)
    pestanas.pack(fill="both", expand=True)
    tab_informe = tk.Frame(pestanas, bg=BLANCO)
    tab_graficas = tk.Frame(pestanas, bg=BLANCO)
    pestanas.add(tab_informe, text="📄 Informe")
    pestanas.add(tab_graficas, text="📈 Gráficas")

    salida = tk.Text(tab_informe, font=("Consolas", 10), bg=BLANCO)
    salida.pack(fill="both", expand=True)

    lbl_kpis = tk.Label(tab_graficas, text="", bg=BLANCO, fg=AZUL_OSCURO, font=("Arial", 9, "bold"))
    lbl_kpis.pack(anchor="w", padx=10, pady=(8, 0))
    fig = Figure(figsize=(7, 5.2), dpi=100, facecolor=BLANCO)
    canvas = FigureCanvasTkAgg(fig, master=tab_graficas)
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

    def dibujar_graficas():
        activos = [c for c in compromisos_don if c[6] == "activo"]
        total = sum(float(c[4]) for c in activos)
        pagado = sum(float(p[2]) for p in pagos_don if p[4] == "exitoso")
        lbl_kpis.config(text=f"Tus compromisos activos: {len(activos)}  |  "
                             f"Comprometido: Bs. {total:,.2f}  |  Pagado: Bs. {pagado:,.2f}")
        _dibujar_donante(fig, compromisos_don, pagos_don)
        canvas.draw()

    pestanas.bind("<<NotebookTabChanged>>",
                  lambda _e: dibujar_graficas() if pestanas.index("current") == 1 else None)

    ultimo = {}  # último informe calculado (lo usa la exportación a Excel)

    def exportar():
        if not ultimo:
            messagebox.showwarning("Sin datos", "Primero genera el reporte.", parent=win)
            return
        nombre_sugerido = f"reporte_{date.today().strftime('%Y%m%d')}_donante{id_donante}.xlsx"
        ruta = filedialog.asksaveasfilename(
            parent=win, title="Exportar reporte a Excel", defaultextension=".xlsx",
            initialfile=nombre_sugerido, filetypes=[("Libro de Excel", "*.xlsx")],
        )
        if not ruta:
            return
        try:
            exportar_excel(ruta, ultimo["sel"], ent_fecha.get(), ultimo["nota"], ultimo["res"])
        except (OSError, PermissionError) as exc:
            messagebox.showerror("Error al exportar", f"No se pudo guardar el archivo:\n{exc}", parent=win)
            return
        messagebox.showinfo("Exportado", f"Reporte guardado en:\n{ruta}", parent=win)

    def actualizar(guardar=False):
        nonlocal historial
        sel = combo_prog.get()
        if not sel:
            return
        id_prog = int(sel.split(" - ")[0])
        nota = txt_obs.get("1.0", tk.END).strip()

        try:
            # solo lo que dona este donante (no se muestran los demás donantes)
            filas_aldea = [f for f in listar_donantes_por_programa(id_prog) if f[0] == id_donante]
            res = calcular_matrices(filas_aldea, pagos_don)
            ultimo.update(res=res, sel=sel, nota=nota)
        except Exception as exc:
            salida.delete("1.0", tk.END)
            salida.insert("1.0", f"Error al calcular: {exc}")
            return

        lineas = [
            "===================================================================",
            f"FECHA: {ent_fecha.get()}  |  {sel}",
            "===================================================================",
            "",
            f"1. TUS DONACIONES EN ESTA ALDEA ({len(res['etiquetas'])}):",
        ]

        if res["etiquetas"]:
            for did, nombre, depto, aldea, monto, freq, estado in res["etiquetas"]:
                lineas.append(f"  • {nombre} (ID #{did} | {depto or 'N/D'}) -> Aldea {aldea} | Bs. {monto:.2f} ({freq}) [{estado.upper()}]")
        else:
            lineas.append("  • Todavía no tienes compromisos en esta aldea.")

        lineas.extend([
            "",
            "2. MATRIZ DE APORTES TRIMESTRALES (Bs.):",
            "  Donante          Mes 1      Mes 2      Mes 3      Total",
            "  -----------------------------------------------------------",
        ])

        if res["matriz"]:
            for (did, nombre, *_), (f1, f2, f3), tf in zip(res["etiquetas"], res["matriz"], res["tot_filas"]):
                etiq = f"#{did} {nombre[:11]:<11}"
                lineas.append(f"  {etiq}  {f1:8.2f}   {f2:8.2f}   {f3:8.2f}   Bs. {tf:8.2f}")
            m1, m2, m3 = res["tot_meses"]
            lineas.append("  -----------------------------------------------------------")
            lineas.append(f"  TOTAL MES      {m1:8.2f}   {m2:8.2f}   {m3:8.2f}   Bs. {res['tot_trimestre']:8.2f}")
        else:
            lineas.append("  (Sin aportes registrados en esta aldea)")

        m1 = res["tot_meses"][0]
        ga, ge, gs = res["gastos"]
        ca, cp, cc = res["conteo"]
        va, vp, vc = res["v_inicial"]
        m1a, m1p, m1c = res["m1_markov"]
        m6a, m6p, m6c = res["m6_markov"]
        estado_conc = "CUADRADO" if res["diferencia"] == 0 else "PENDIENTE DE COBRO"

        lineas.extend([
            "",
            f"3. DISTRIBUCIÓN DEL GASTO SOCIAL (Base Mes 1 = Bs. {m1:.2f}):",
            f"  • Alimentación (50%): Bs. {ga:.2f}",
            f"  • Educación    (30%): Bs. {ge:.2f}",
            f"  • Salud        (20%): Bs. {gs:.2f}",
            "",
            "4. PROYECCIÓN DE RETENCIÓN (CADENA DE MÁRKOV):",
            f"  • Conteo real -> Activos: {ca} | Pausados: {cp} | Cancelados: {cc}",
            f"  • Inicial     -> Activos: {va:.1f}% | Pausados: {vp:.1f}% | Cancelados: {vc:.1f}%",
                        f"  • Mes 1       -> Activos: {m1a:.1f}% | Pausados: {m1p:.1f}% | Cancelados: {m1c:.1f}%",
            f"  • Mes 6       -> Activos: {m6a:.1f}% | Pausados: {m6p:.1f}% | Cancelados: {m6c:.1f}%",
            "",
            "5. CONCILIACIÓN DE MATRICES (A - B):",
            f"  • Comprometido mensual (A): Bs. {m1:.2f}",
            f"  • Pagos exitosos       (B): Bs. {res['pagado']:.2f}",
            f"  • Diferencia (A - B):       Bs. {res['diferencia']:.2f} ({estado_conc})",
            "",
            f"OBSERVACIONES: {nota}",
        ])

        texto_final = "\n".join(lineas)

        if guardar:
            try:
                id_rep = guardar_reporte(id_prog, id_donante, hoy.strftime("%Y-%m-%d"), texto_final)
                historial = listar_reportes_donante(id_donante)
                messagebox.showinfo("Guardado", f"Reporte #{id_rep} guardado en MySQL.", parent=win)
            except Error as err:
                messagebox.showerror("Error BD", str(err), parent=win)

        if historial:
            texto_final += "\n\nHISTORIAL DE REPORTES GUARDADOS:\n"
            for rid, rprog, rfec, _ in historial[:5]:
                texto_final += f"  • Reporte #{rid} | {rfec} | {rprog}\n"

        salida.delete("1.0", tk.END)
        salida.insert("1.0", texto_final)

    combo_prog.bind("<<ComboboxSelected>>", lambda _e: actualizar(False))

    tk.Button(izq, text="📊 GUARDAR REPORTE EN BD", bg=VERDE, fg=BLANCO,
              font=("Arial", 10, "bold"), pady=10, command=lambda: actualizar(True)).pack(fill="x", padx=15, pady=(12, 6))
    tk.Button(izq, text="💰 MI DINERO (gráficas del donante)", bg=AZUL, fg=BLANCO,
              font=("Arial", 10, "bold"), pady=8,
              command=lambda: abrir_mi_dinero(win, id_donante)).pack(fill="x", padx=15, pady=(0, 6))
    tk.Button(izq, text="📥 EXPORTAR A EXCEL", bg="#217346", fg=BLANCO,
              font=("Arial", 10, "bold"), pady=8, command=exportar).pack(fill="x", padx=15, pady=(0, 6))
    tk.Button(izq, text="Recalcular", bg=FONDO, font=("Arial", 9),
              command=lambda: actualizar(False)).pack(fill="x", padx=15)

    actualizar(False)
