"""Cálculos matemáticos del reporte (sin pantallas, solo números)."""


def calcular_matrices(filas, pagos):
    """
    filas: compromisos del donante en una aldea
           (id, nombre, departamento, aldea, monto, frecuencia, estado)
    pagos: pagos del donante (id_pago, id_compromiso, monto, fecha, estado)
    Devuelve un diccionario con todos los resultados.
    """
    # ---------- 1. Matriz trimestral (Mes 1, Mes 2, Mes 3) ----------
    matriz = []
    activos = 0
    pausados = 0
    cancelados = 0

    for fila in filas:
        monto = float(fila[4])
        frecuencia = fila[5]
        estado = fila[6]

        if estado == "activo":
            activos = activos + 1
            if frecuencia == "unico":
                matriz.append((monto, 0.0, 0.0))   # se paga una sola vez
            else:
                matriz.append((monto, monto, monto))
        elif estado == "pausado":
            pausados = pausados + 1
            matriz.append((monto, 0.0, 0.0))
        else:
            cancelados = cancelados + 1
            matriz.append((0.0, 0.0, 0.0))

    total_por_fila = []
    mes1 = mes2 = mes3 = 0.0
    for m1, m2, m3 in matriz:
        total_por_fila.append(round(m1 + m2 + m3, 2))
        mes1 = mes1 + m1
        mes2 = mes2 + m2
        mes3 = mes3 + m3
    mes1, mes2, mes3 = round(mes1, 2), round(mes2, 2), round(mes3, 2)
    total_trimestre = round(mes1 + mes2 + mes3, 2)

    # ---------- 2. Distribución del gasto (50% / 30% / 20%) ----------
    gasto_alimentacion = round(mes1 * 0.50, 2)
    gasto_educacion = round(mes1 * 0.30, 2)
    gasto_salud = round(mes1 * 0.20, 2)

    # ---------- 3. Cadena de Márkov (proyección de 1 y 6 meses) ----------
    total = len(filas)
    if total > 0:
        a = round(activos * 100 / total, 2)     # % activos
        p = round(pausados * 100 / total, 2)    # % pausados
        c = round(cancelados * 100 / total, 2)  # % cancelados
    else:
        a, p, c = 0.0, 0.0, 100.0
    inicial = (a, p, c)

    despues_1_mes = inicial
    for mes in range(1, 7):
        nuevo_a = round(a * 0.85 + p * 0.30, 2)
        nuevo_p = round(a * 0.10 + p * 0.50, 2)
        nuevo_c = round(a * 0.05 + p * 0.20 + c * 1.00, 2)
        a, p, c = nuevo_a, nuevo_p, nuevo_c
        if mes == 1:
            despues_1_mes = (a, p, c)
    despues_6_meses = (a, p, c)

    # ---------- 4. Conciliación: comprometido (A) menos pagado (B) ----------
    pagado = 0.0
    for pago in pagos:
        if pago[4] == "exitoso":
            pagado = pagado + float(pago[2])
    pagado = round(pagado, 2)
    diferencia = round(mes1 - pagado, 2)

    return {
        "filas": filas,
        "matriz": matriz,
        "total_por_fila": total_por_fila,
        "meses": (mes1, mes2, mes3),
        "total_trimestre": total_trimestre,
        "gastos": (gasto_alimentacion, gasto_educacion, gasto_salud),
        "conteo": (activos, pausados, cancelados),
        "inicial": inicial,
        "markov_1": despues_1_mes,
        "markov_6": despues_6_meses,
        "pagado": pagado,
        "diferencia": diferencia,
    }
