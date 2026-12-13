"""Exporta el reporte a un archivo Excel (una hoja por sección)."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

MONEDA = '"Bs." #,##0.00'
NEGRITA = Font(bold=True)


def poner_encabezado(hoja, textos):
    """Escribe la fila 1 con fondo azul y letras blancas."""
    for columna, texto in enumerate(textos, start=1):
        celda = hoja.cell(row=1, column=columna, value=texto)
        celda.fill = PatternFill("solid", fgColor="0B4F6C")
        celda.font = Font(bold=True, color="FFFFFF")


def exportar_excel(ruta, titulo, fecha, nota, res):
    libro = Workbook()

    # ----- Hoja 1: Resumen y conciliación -----
    hoja = libro.active
    hoja.title = "Resumen"
    hoja["A1"] = "ALDEAS INFANTILES SOS - REPORTE"
    hoja["A1"].font = Font(bold=True, size=14)
    hoja["A2"], hoja["B2"] = "Programa / Aldea", titulo
    hoja["A3"], hoja["B3"] = "Fecha", fecha
    hoja["A4"], hoja["B4"] = "Observaciones", nota
    hoja["A7"], hoja["B7"] = "Comprometido mensual (A)", res["meses"][0]
    hoja["A8"], hoja["B8"] = "Pagos exitosos (B)", res["pagado"]
    hoja["A9"], hoja["B9"] = "Diferencia (A - B)", "=B7-B8"
    hoja["C9"] = '=IF(B9=0,"CUADRADO","PENDIENTE DE COBRO")'
    for fila in (7, 8, 9):
        hoja.cell(row=fila, column=2).number_format = MONEDA
    hoja.column_dimensions["A"].width = 28
    hoja.column_dimensions["B"].width = 40

    # ----- Hoja 2: Donaciones -----
    hoja = libro.create_sheet("Donaciones")
    poner_encabezado(hoja, ["ID", "Nombre", "Departamento", "Aldea", "Monto (Bs.)", "Frecuencia", "Estado"])
    for numero, fila in enumerate(res["filas"], start=2):
        id_donante, nombre, depto, aldea, monto, frecuencia, estado = fila
        valores = (id_donante, nombre, depto, aldea, float(monto), frecuencia, estado.upper())
        for columna, valor in enumerate(valores, start=1):
            hoja.cell(row=numero, column=columna, value=valor)
        hoja.cell(row=numero, column=5).number_format = MONEDA

    # ----- Hoja 3: Matriz trimestral (los totales son fórmulas de Excel) -----
    hoja = libro.create_sheet("Matriz trimestral")
    poner_encabezado(hoja, ["Donante", "Mes 1", "Mes 2", "Mes 3", "Total"])
    for numero, (fila, valores) in enumerate(zip(res["filas"], res["matriz"]), start=2):
        hoja.cell(row=numero, column=1, value=f"#{fila[0]} {fila[1]}")
        for columna, valor in enumerate(valores, start=2):
            hoja.cell(row=numero, column=columna, value=valor).number_format = MONEDA
        hoja.cell(row=numero, column=5, value=f"=SUM(B{numero}:D{numero})").number_format = MONEDA

    fila_total = len(res["matriz"]) + 2
    hoja.cell(row=fila_total, column=1, value="TOTAL").font = NEGRITA
    for columna, letra in ((2, "B"), (3, "C"), (4, "D"), (5, "E")):
        celda = hoja.cell(row=fila_total, column=columna)
        if len(res["matriz"]) > 0:
            celda.value = f"=SUM({letra}2:{letra}{fila_total - 1})"
        else:
            celda.value = 0
        celda.font = NEGRITA
        celda.number_format = MONEDA
    hoja.column_dimensions["A"].width = 30

    # ----- Hoja 4: Gasto social -----
    hoja = libro.create_sheet("Gasto social")
    poner_encabezado(hoja, ["Rubro", "Porcentaje", "Monto (Bs.)"])
    hoja["E1"], hoja["F1"] = "Base Mes 1", res["meses"][0]
    hoja["F1"].number_format = MONEDA
    rubros = (("Alimentación", 0.50), ("Educación", 0.30), ("Salud", 0.20))
    for numero, (rubro, porcentaje) in enumerate(rubros, start=2):
        hoja.cell(row=numero, column=1, value=rubro)
        hoja.cell(row=numero, column=2, value=porcentaje).number_format = "0%"
        hoja.cell(row=numero, column=3, value=f"=B{numero}*$F$1").number_format = MONEDA
    hoja.column_dimensions["A"].width = 16
    hoja.column_dimensions["C"].width = 16

    # ----- Hoja 5: Cadena de Márkov -----
    hoja = libro.create_sheet("Markov")
    poner_encabezado(hoja, ["Momento", "Activos (%)", "Pausados (%)", "Cancelados (%)"])
    momentos = (("Inicial", res["inicial"]), ("Mes 1", res["markov_1"]), ("Mes 6", res["markov_6"]))
    for numero, (momento, valores) in enumerate(momentos, start=2):
        hoja.cell(row=numero, column=1, value=momento)
        for columna, valor in enumerate(valores, start=2):
            hoja.cell(row=numero, column=columna, value=valor)
    hoja["A6"] = "Conteo real"
    for columna, valor in enumerate(res["conteo"], start=2):
        hoja.cell(row=6, column=columna, value=valor)
    for letra in "BCD":
        hoja.column_dimensions[letra].width = 16

    libro.save(ruta)
