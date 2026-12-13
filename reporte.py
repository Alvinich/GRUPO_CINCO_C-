"""Pantallas de reportes: informe matemático, gráficas, 'Mi dinero' y exportación a Excel."""
import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from mysql.connector import Error

from calculos import calcular_matrices
from conexion1 import (compromisos_de_donante, compromisos_de_donante_en_programa,
                       guardar_reporte, listar_programas, listar_reportes_donante,
                       obtener_donante, pagos_de_donante)
from estilos import (AZUL, AZUL_OSCURO, BLANCO, CELESTE, FONDO, VERDE, poner_logo)
from excel import exportar_excel
from graficas import dibujar_donante


def crear_barra_superior(ventana, titulo, texto_derecha):
    barra = tk.Frame(ventana, bg=AZUL_OSCURO, height=55)
    barra.pack(fill="x")
    poner_logo(barra, 8, AZUL_OSCURO, side="left", padx=(15, 0), pady=6)
    tk.Label(barra, text=titulo, bg=AZUL_OSCURO, fg=BLANCO,
             font=("Arial", 12, "bold")).pack(side="left", padx=20, pady=14)
    tk.Label(barra, text=texto_derecha, bg=AZUL_OSCURO, fg=CELESTE,
             font=("Arial", 10, "bold")).pack(side="right", padx=20)


# =====================================================================
#  Pantalla "Mi dinero"
# =====================================================================
def abrir_mi_dinero(padre, id_donante=None):
    if id_donante is None:
        messagebox.showwarning("Aviso", "Inicia sesión primero.", parent=padre)
        return

    try:
        donante = obtener_donante(id_donante)
        compromisos = compromisos_de_donante(id_donante)
        pagos = pagos_de_donante(id_donante)
    except Error as error:
        messagebox.showerror("Error BD", str(error), parent=padre)
        return
    nombre = donante[1]

    ventana = tk.Toplevel(padre)
    ventana.title(f"Mi dinero - {nombre}")
    ventana.geometry("1000x760")
    ventana.configure(bg=FONDO)
    crear_barra_superior(ventana, "ALDEAS INFANTILES SOS  •  ¿DÓNDE VA MI DINERO?",
                         f"{nombre} (#{id_donante})")

    # Resumen en una línea
    activos = [c for c in compromisos if c[6] == "activo"]
    total_comprometido = sum(float(c[4]) for c in activos)
    total_pagado = sum(float(p[2]) for p in pagos if p[4] == "exitoso")
    tk.Label(ventana, bg=FONDO, fg=AZUL_OSCURO, font=("Arial", 10, "bold"),
             text=f"Compromisos activos: {len(activos)}  |  "
                  f"Comprometido: Bs. {total_comprometido:,.2f}  |  "
                  f"Pagado: Bs. {total_pagado:,.2f}").pack(anchor="w", padx=20, pady=(10, 0))

    # Gráficas
    fig = Figure(figsize=(9, 5.4), dpi=100, facecolor=BLANCO)
    lienzo = FigureCanvasTkAgg(fig, master=ventana)
    lienzo.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=8)
    dibujar_donante(fig, compromisos, pagos)
    lienzo.draw()

    # Tabla con los compromisos
    columnas = (("programa", "Programa", 260), ("aldea", "Aldea", 160),
                ("monto", "Monto (Bs.)", 110), ("frecuencia", "Frecuencia", 110),
                ("estado", "Estado", 110))
    tabla = ttk.Treeview(ventana, columns=[c[0] for c in columnas], show="headings", height=4)
    for clave, titulo, ancho in columnas:
        tabla.heading(clave, text=titulo)
        tabla.column(clave, width=ancho, anchor="w")
    for c in compromisos:
        tabla.insert("", "end", values=(c[2], c[3], f"{float(c[4]):.2f}", c[5], c[6]))
    tabla.pack(fill="x", padx=15, pady=(0, 15))


# =====================================================================
#  Texto del informe
# =====================================================================
def armar_informe(res, programa, fecha, nota):
    """Convierte los resultados de calcular_matrices() en un texto para mostrar."""
    mes1, mes2, mes3 = res["meses"]
    alimentacion, educacion, salud = res["gastos"]
    activos, pausados, cancelados = res["conteo"]
    estado_conciliacion = "CUADRADO" if res["diferencia"] == 0 else "PENDIENTE DE COBRO"

    lineas = []
    lineas.append("=" * 67)
    lineas.append(f"FECHA: {fecha}  |  {programa}")
    lineas.append("=" * 67)
    lineas.append("")
    lineas.append(f"1. TUS DONACIONES EN ESTA ALDEA ({len(res['filas'])}):")
    if res["filas"]:
        for id_donante, nombre, depto, aldea, monto, frecuencia, estado in res["filas"]:
            lineas.append(f"  • {nombre} (ID #{id_donante} | {depto}) -> Aldea {aldea} | "
                          f"Bs. {float(monto):.2f} ({frecuencia}) [{estado.upper()}]")
    else:
        lineas.append("  • Todavía no tienes compromisos en esta aldea.")

    lineas.append("")
    lineas.append("2. MATRIZ DE APORTES TRIMESTRALES (Bs.):")
    lineas.append("  Donante          Mes 1      Mes 2      Mes 3      Total")
    lineas.append("  " + "-" * 59)
    for fila, valores, total in zip(res["filas"], res["matriz"], res["total_por_fila"]):
        etiqueta = f"#{fila[0]} {fila[1][:11]:<11}"
        lineas.append(f"  {etiqueta}  {valores[0]:8.2f}   {valores[1]:8.2f}   "
                      f"{valores[2]:8.2f}   Bs. {total:8.2f}")
    lineas.append("  " + "-" * 59)
    lineas.append(f"  TOTAL MES      {mes1:8.2f}   {mes2:8.2f}   {mes3:8.2f}   "
                  f"Bs. {res['total_trimestre']:8.2f}")

    lineas.append("")
    lineas.append(f"3. DISTRIBUCIÓN DEL GASTO SOCIAL (Base Mes 1 = Bs. {mes1:.2f}):")
    lineas.append(f"  • Alimentación (50%): Bs. {alimentacion:.2f}")
    lineas.append(f"  • Educación    (30%): Bs. {educacion:.2f}")
    lineas.append(f"  • Salud        (20%): Bs. {salud:.2f}")

    lineas.append("")
    lineas.append("4. PROYECCIÓN DE RETENCIÓN (CADENA DE MÁRKOV):")
    lineas.append(f"  • Conteo real -> Activos: {activos} | Pausados: {pausados} | Cancelados: {cancelados}")
    for nombre, (a, p, c) in (("Inicial    ", res["inicial"]),
                              ("Mes 1      ", res["markov_1"]),
                              ("Mes 6      ", res["markov_6"])):
        lineas.append(f"  • {nombre} -> Activos: {a:.1f}% | Pausados: {p:.1f}% | Cancelados: {c:.1f}%")

    lineas.append("")
    lineas.append("5. CONCILIACIÓN (A - B):")
    lineas.append(f"  • Comprometido mensual (A): Bs. {mes1:.2f}")
    lineas.append(f"  • Pagos exitosos       (B): Bs. {res['pagado']:.2f}")
    lineas.append(f"  • Diferencia (A - B):       Bs. {res['diferencia']:.2f} ({estado_conciliacion})")
    lineas.append("")
    lineas.append(f"OBSERVACIONES: {nota}")
    return "\n".join(lineas)


# =====================================================================
#  Pantalla "Reportes"
# =====================================================================
def abrir(padre, id_donante=None):
    if id_donante is None:
        messagebox.showwarning("Aviso", "Inicia sesión primero.", parent=padre)
        return

    try:
        donante = obtener_donante(id_donante)
        programas = listar_programas()
        compromisos = compromisos_de_donante(id_donante)
        pagos = pagos_de_donante(id_donante)
        historial = listar_reportes_donante(id_donante)
    except Error as error:
        messagebox.showerror("Error BD", str(error), parent=padre)
        return

    if donante is None:
        messagebox.showerror("Error", "Donante no encontrado.", parent=padre)
        return
    _id, nombre, correo, departamento = donante

    ventana = tk.Toplevel(padre)
    ventana.title(f"Reportes - {nombre} (ID #{id_donante})")
    ventana.geometry("1200x700")
    ventana.configure(bg=FONDO)
    crear_barra_superior(ventana, "ALDEAS INFANTILES SOS  •  SISTEMA DE REPORTES",
                         f"Donante: {nombre} (#{id_donante})")

    # ----- lado izquierdo: formulario -----
    izq = tk.Frame(ventana, bg=BLANCO, width=385)
    izq.pack(side="left", fill="y", padx=15, pady=15)
    izq.pack_propagate(False)

    tk.Label(izq, text="Nuevo Reporte", bg=BLANCO, font=("Arial", 15, "bold")).pack(anchor="w", padx=15, pady=(12, 2))

    tarjeta = tk.Frame(izq, bg="#F0F8FF", highlightbackground=AZUL, highlightthickness=1)
    tarjeta.pack(fill="x", padx=15, pady=10, ipady=5, ipadx=8)
    tk.Label(tarjeta, text=f"ID Donante: #{id_donante} | Ciudad: {departamento}", bg="#F0F8FF",
             fg=AZUL_OSCURO, font=("Arial", 9, "bold")).pack(anchor="w", padx=5)
    tk.Label(tarjeta, text=f"Nombre: {nombre}", bg="#F0F8FF", font=("Arial", 9)).pack(anchor="w", padx=5)
    tk.Label(tarjeta, text=f"Correo: {correo}", bg="#F0F8FF", fg="#444444",
             font=("Arial", 8)).pack(anchor="w", padx=5)

    tk.Label(izq, text="Programa / Aldea:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(6, 2))
    opciones = [f"{id_p} - {nom} - Aldea {ald}" for id_p, nom, ald in programas]
    combo_programa = ttk.Combobox(izq, values=opciones, state="readonly", width=38)
    combo_programa.pack(padx=15, fill="x")
    if opciones:
        combo_programa.current(0)
    # Si ya tiene compromisos, se elige el programa del más reciente
    if compromisos:
        id_reciente = compromisos[0][1]
        for numero, texto in enumerate(opciones):
            if texto.startswith(f"{id_reciente} - "):
                combo_programa.current(numero)

    hoy = date.today()
    fecha_texto = hoy.strftime("%d/%m/%Y")
    tk.Label(izq, text="Fecha:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(10, 2))
    entry_fecha = tk.Entry(izq, font=("Arial", 10), bg="#f0f0f0")
    entry_fecha.insert(0, fecha_texto)
    entry_fecha.config(state="readonly")
    entry_fecha.pack(padx=15, fill="x", ipady=3)

    tk.Label(izq, text="Observaciones:", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(10, 2))
    caja_obs = tk.Text(izq, height=4, font=("Arial", 10))
    caja_obs.pack(padx=15, fill="x")
    caja_obs.insert("1.0", f"Reporte generado por {nombre}.")

    # ----- lado derecho: pestañas Informe y Gráficas -----
    der = tk.Frame(ventana, bg=FONDO)
    der.pack(side="right", fill="both", expand=True, padx=15, pady=15)
    tk.Label(der, text="Resultado del Informe Matemático", bg=FONDO,
             font=("Arial", 14, "bold")).pack(anchor="w", pady=(0, 8))

    pestanas = ttk.Notebook(der)
    pestanas.pack(fill="both", expand=True)
    pestana_informe = tk.Frame(pestanas, bg=BLANCO)
    pestana_graficas = tk.Frame(pestanas, bg=BLANCO)
    pestanas.add(pestana_informe, text="Informe")
    pestanas.add(pestana_graficas, text="Gráficas")

    salida = tk.Text(pestana_informe, font=("Consolas", 10), bg=BLANCO)
    salida.pack(fill="both", expand=True)

    fig = Figure(figsize=(7, 5.2), dpi=100, facecolor=BLANCO)
    lienzo = FigureCanvasTkAgg(fig, master=pestana_graficas)
    lienzo.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

    def al_cambiar_pestana(_evento):
        if pestanas.index("current") == 1:  # la pestaña de gráficas
            dibujar_donante(fig, compromisos, pagos)
            lienzo.draw()

    pestanas.bind("<<NotebookTabChanged>>", al_cambiar_pestana)

    ultimo = {}  # guarda el último informe calculado (lo usa el botón de Excel)

    def actualizar(guardar=False):
        nonlocal historial
        if combo_programa.get() == "":
            return
        id_programa = int(combo_programa.get().split(" - ")[0])
        nota = caja_obs.get("1.0", tk.END).strip()

        try:
            filas = compromisos_de_donante_en_programa(id_donante, id_programa)
            res = calcular_matrices(filas, pagos)
        except Error as error:
            messagebox.showerror("Error BD", str(error), parent=ventana)
            return

        ultimo["res"] = res
        ultimo["programa"] = combo_programa.get()
        ultimo["nota"] = nota

        texto = armar_informe(res, combo_programa.get(), fecha_texto, nota)

        if guardar:
            try:
                numero = guardar_reporte(id_programa, id_donante, hoy.strftime("%Y-%m-%d"), texto)
                historial = listar_reportes_donante(id_donante)
                messagebox.showinfo("Guardado", f"Reporte #{numero} guardado en MySQL.", parent=ventana)
            except Error as error:
                messagebox.showerror("Error BD", str(error), parent=ventana)

        if historial:
            texto = texto + "\n\nHISTORIAL DE REPORTES GUARDADOS:\n"
            for id_reporte, programa, fecha, _contenido in historial[:5]:
                texto = texto + f"  • Reporte #{id_reporte} | {fecha} | {programa}\n"

        salida.delete("1.0", tk.END)
        salida.insert("1.0", texto)

    def exportar():
        if not ultimo:
            messagebox.showwarning("Sin datos", "Primero genera el reporte.", parent=ventana)
            return
        sugerido = f"reporte_{hoy.strftime('%Y%m%d')}_donante{id_donante}.xlsx"
        ruta = filedialog.asksaveasfilename(parent=ventana, title="Exportar a Excel",
                                            defaultextension=".xlsx", initialfile=sugerido,
                                            filetypes=[("Libro de Excel", "*.xlsx")])
        if ruta == "":
            return
        try:
            exportar_excel(ruta, ultimo["programa"], fecha_texto, ultimo["nota"], ultimo["res"])
        except OSError as error:
            messagebox.showerror("Error al exportar", f"No se pudo guardar:\n{error}", parent=ventana)
            return
        messagebox.showinfo("Exportado", f"Reporte guardado en:\n{ruta}", parent=ventana)

    combo_programa.bind("<<ComboboxSelected>>", lambda _e: actualizar(False))

    tk.Button(izq, text="GUARDAR REPORTE EN BD", bg=VERDE, fg=BLANCO, font=("Arial", 10, "bold"),
              pady=10, command=lambda: actualizar(True)).pack(fill="x", padx=15, pady=(12, 6))
    tk.Button(izq, text="MI DINERO (gráficas)", bg=AZUL, fg=BLANCO, font=("Arial", 10, "bold"),
              pady=8, command=lambda: abrir_mi_dinero(ventana, id_donante)).pack(fill="x", padx=15, pady=(0, 6))
    tk.Button(izq, text="EXPORTAR A EXCEL", bg="#217346", fg=BLANCO, font=("Arial", 10, "bold"),
              pady=8, command=exportar).pack(fill="x", padx=15, pady=(0, 6))
    tk.Button(izq, text="Recalcular", bg=FONDO, font=("Arial", 9),
              command=lambda: actualizar(False)).pack(fill="x", padx=15)

    actualizar(False)
