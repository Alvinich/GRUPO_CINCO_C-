"""Todo lo que habla con MySQL. Las pantallas solo llaman a estas funciones."""
import hashlib

import mysql.connector

# Cambia aquí tu contraseña de MySQL
CLAVE_MYSQL = "123456pp"


def encriptar_contrasena(contrasena):
    return hashlib.sha256(contrasena.encode("utf-8")).hexdigest()


def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=CLAVE_MYSQL,
        database="donaciones",
        port=3306,
        use_pure=True,
    )


def ejecutar(consulta, parametros=(), traer_datos=False):
    """Abre la conexión, ejecuta la consulta y siempre la cierra."""
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(consulta, parametros)
        if traer_datos:
            return cursor.fetchall()
        conexion.commit()
        return cursor.lastrowid
    finally:
        conexion.close()


# ---------- Donantes ----------
def guardar_donante(nombre, email, departamento, contrasena, fecha_nacimiento, carnet, usuario):
    ejecutar(
        "INSERT INTO donante (nombre, email, departamento, contrasena, "
        "fecha_nacimiento, carnet, usuario) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (nombre, email, departamento, encriptar_contrasena(contrasena),
         fecha_nacimiento, carnet, usuario),
    )


def obtener_donante(id_donante):
    """Devuelve (id, nombre, email, departamento) o None si no existe."""
    filas = ejecutar(
        "SELECT id_donante, nombre, email, departamento FROM donante WHERE id_donante = %s",
        (id_donante,),
        traer_datos=True,
    )
    return filas[0] if filas else None


def usuario_existe(usuario):
    filas = ejecutar("SELECT 1 FROM donante WHERE usuario = %s", (usuario,), traer_datos=True)
    return len(filas) > 0


def verificar_login(usuario, contrasena):
    """Devuelve (id_donante, nombre) si los datos son correctos; si no, None."""
    filas = ejecutar(
        "SELECT id_donante, nombre FROM donante WHERE usuario = %s AND contrasena = %s",
        (usuario, encriptar_contrasena(contrasena)),
        traer_datos=True,
    )
    return filas[0] if filas else None


# ---------- Programas ----------
PROGRAMAS_INICIALES = (
    ("Cuidado Alternativo", "La Paz"),
    ("Educación y Desarrollo", "Cochabamba"),
    ("Salud y Nutrición", "Santa Cruz"),
    ("Fortalecimiento Familiar", "Tarija"),
)


def asegurar_programas():
    """Si la tabla programa está vacía, agrega los 4 programas iniciales."""
    filas = ejecutar("SELECT id_programa FROM programa LIMIT 1", traer_datos=True)
    if not filas:
        for nombre, aldea in PROGRAMAS_INICIALES:
            ejecutar("INSERT INTO programa (nombre, aldea) VALUES (%s, %s)", (nombre, aldea))


def listar_programas():
    return ejecutar(
        "SELECT id_programa, nombre, aldea FROM programa ORDER BY id_programa",
        traer_datos=True,
    )


def actualizar_programa(id_programa, nombre, aldea):
    ejecutar(
        "UPDATE programa SET nombre = %s, aldea = %s WHERE id_programa = %s",
        (nombre, aldea, id_programa),
    )


# ---------- Compromisos ----------
def guardar_compromiso(id_donante, id_programa, monto, frecuencia, fecha_inicio, estado):
    ejecutar(
        "INSERT INTO compromiso (id_donante, id_programa, monto, frecuencia, fecha_inicio, estado) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (id_donante, id_programa, monto, frecuencia, fecha_inicio, estado),
    )


def compromisos_de_donante(id_donante):
    """(id_compromiso, id_programa, programa, aldea, monto, frecuencia, estado)"""
    return ejecutar(
        "SELECT c.id_compromiso, p.id_programa, p.nombre, p.aldea, "
        "c.monto, c.frecuencia, c.estado "
        "FROM compromiso c JOIN programa p ON c.id_programa = p.id_programa "
        "WHERE c.id_donante = %s ORDER BY c.id_compromiso DESC",
        (id_donante,),
        traer_datos=True,
    )


def pagos_de_donante(id_donante):
    """(id_pago, id_compromiso, monto, fecha, estado)"""
    return ejecutar(
        "SELECT pg.id_pago, pg.id_compromiso, pg.monto, pg.fecha, pg.estado "
        "FROM pago pg JOIN compromiso c ON pg.id_compromiso = c.id_compromiso "
        "WHERE c.id_donante = %s ORDER BY pg.fecha DESC",
        (id_donante,),
        traer_datos=True,
    )


def compromisos_de_donante_en_programa(id_donante, id_programa):
    """(id_donante, nombre, departamento, aldea, monto, frecuencia, estado)"""
    return ejecutar(
        "SELECT d.id_donante, d.nombre, d.departamento, p.aldea, "
        "c.monto, c.frecuencia, c.estado "
        "FROM compromiso c "
        "JOIN donante d ON c.id_donante = d.id_donante "
        "JOIN programa p ON c.id_programa = p.id_programa "
        "WHERE c.id_donante = %s AND c.id_programa = %s "
        "ORDER BY c.id_compromiso DESC",
        (id_donante, id_programa),
        traer_datos=True,
    )


# ---------- Reportes guardados ----------
def guardar_reporte(id_programa, id_donante, fecha, contenido):
    """Guarda el reporte y devuelve su número."""
    return ejecutar(
        "INSERT INTO reporte (id_programa, id_donante, fecha, contenido) VALUES (%s, %s, %s, %s)",
        (id_programa, id_donante, fecha, contenido),
    )


def listar_reportes_donante(id_donante):
    """(id_reporte, programa, fecha, contenido)"""
    return ejecutar(
        "SELECT r.id_reporte, p.nombre, r.fecha, r.contenido "
        "FROM reporte r JOIN programa p ON r.id_programa = p.id_programa "
        "WHERE r.id_donante = %s ORDER BY r.id_reporte DESC",
        (id_donante,),
        traer_datos=True,
    )


# ---------- Datos para las gráficas generales ----------
def resumen_kpis():
    """Devuelve (donantes, compromisos activos, comprometido mensual, total recaudado)."""
    donantes = ejecutar("SELECT COUNT(*) FROM donante", traer_datos=True)[0][0]
    activos = ejecutar(
        "SELECT COUNT(*) FROM compromiso WHERE estado = 'activo'", traer_datos=True)[0][0]
    mensual = ejecutar(
        "SELECT COALESCE(SUM(monto), 0) FROM compromiso "
        "WHERE estado = 'activo' AND frecuencia = 'mensual'", traer_datos=True)[0][0]
    recaudado = ejecutar(
        "SELECT COALESCE(SUM(monto), 0) FROM pago WHERE estado = 'exitoso'",
        traer_datos=True)[0][0]
    return int(donantes), int(activos), float(mensual), float(recaudado)


def comprometido_por_mes():
    return ejecutar(
        "SELECT LEFT(fecha_inicio, 7) AS mes, SUM(monto) "
        "FROM compromiso WHERE estado <> 'cancelado' GROUP BY mes ORDER BY mes",
        traer_datos=True,
    )


def recaudado_por_mes():
    return ejecutar(
        "SELECT LEFT(fecha, 7) AS mes, SUM(monto) "
        "FROM pago WHERE estado = 'exitoso' GROUP BY mes ORDER BY mes",
        traer_datos=True,
    )


def comprometido_por_programa():
    return ejecutar(
        "SELECT p.nombre, COALESCE(SUM(c.monto), 0) "
        "FROM programa p LEFT JOIN compromiso c "
        "ON c.id_programa = p.id_programa AND c.estado = 'activo' "
        "GROUP BY p.id_programa, p.nombre ORDER BY p.id_programa",
        traer_datos=True,
    )


def compromisos_por_estado():
    return ejecutar("SELECT estado, COUNT(*) FROM compromiso GROUP BY estado", traer_datos=True)


def top_donantes(limite=5):
    return ejecutar(
        "SELECT d.nombre, SUM(c.monto) FROM compromiso c "
        "JOIN donante d ON d.id_donante = c.id_donante "
        "WHERE c.estado = 'activo' "
        "GROUP BY d.id_donante, d.nombre ORDER BY 2 DESC LIMIT %s",
        (limite,),
        traer_datos=True,
    )


if __name__ == "__main__":
    conectar().close()
    print("¡Conexión exitosa con MySQL!")
