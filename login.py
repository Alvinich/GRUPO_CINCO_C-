"""Pantalla de inicio de sesión y ventana para crear una cuenta."""
import re
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from mysql.connector import Error

from conexion1 import guardar_donante, usuario_existe, verificar_login
from estilos import AZUL, AZUL_OSCURO, BLANCO, CELESTE, PANEL, poner_logo

DEPARTAMENTOS = ("Beni", "Chuquisaca", "Cochabamba", "La Paz", "Oruro",
                 "Pando", "Potosí", "Santa Cruz", "Tarija")
MESES = ("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
         "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre")
EDAD_MINIMA = 18


def calcular_edad(nacimiento):
    hoy = date.today()
    edad = hoy.year - nacimiento.year
    # si todavía no cumplió años este año, restamos 1
    if (hoy.month, hoy.day) < (nacimiento.month, nacimiento.day):
        edad = edad - 1
    return edad


def abrir(padre, al_ingresar, al_cerrar):
    """Muestra el login. Si los datos son correctos llama a al_ingresar(id, nombre)."""
    ventana = tk.Toplevel(padre)
    ventana.title("Iniciar sesión - Aldeas Infantiles SOS")
    ventana.geometry("820x480")
    ventana.configure(bg=BLANCO)
    ventana.resizable(False, False)
    ventana.protocol("WM_DELETE_WINDOW", al_cerrar)

    # ----- lado izquierdo (azul) -----
    izq = tk.Frame(ventana, bg=PANEL, width=360)
    izq.pack(side="left", fill="y")
    izq.pack_propagate(False)
    poner_logo(izq, 2, PANEL, pady=(45, 8))
    tk.Label(izq, text="ALDEAS INFANTILES SOS", bg=PANEL, fg=BLANCO,
             font=("Arial", 13, "bold")).pack()
    tk.Label(izq, text="Bienvenido\nde nuevo", bg=PANEL, fg=BLANCO,
             font=("Arial", 24, "bold"), justify="left").pack(anchor="w", padx=25, pady=(30, 10))
    tk.Label(izq, text="Ingresa con tu nombre de usuario y contraseña.",
             bg=PANEL, fg=CELESTE, font=("Arial", 11), justify="left",
             wraplength=310).pack(anchor="w", padx=25)

    # ----- lado derecho (formulario) -----
    der = tk.Frame(ventana, bg=BLANCO)
    der.pack(side="right", fill="both", expand=True, padx=40, pady=30)
    tk.Label(der, text="Iniciar sesión", bg=BLANCO, font=("Arial", 18, "bold")).pack(anchor="w")

    tk.Label(der, text="Nombre de usuario", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w", pady=(18, 0))
    entry_usuario = tk.Entry(der, font=("Arial", 11))
    entry_usuario.pack(fill="x", ipady=4, pady=(2, 12))

    tk.Label(der, text="Contraseña", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w")
    entry_pass = tk.Entry(der, font=("Arial", 11), show="*")
    entry_pass.pack(fill="x", ipady=4, pady=(2, 6))

    mostrar = tk.BooleanVar(value=False)

    def mostrar_u_ocultar():
        if mostrar.get():
            entry_pass.config(show="")
        else:
            entry_pass.config(show="*")

    tk.Checkbutton(der, text="Mostrar contraseña", variable=mostrar, bg=BLANCO,
                   command=mostrar_u_ocultar).pack(anchor="w", pady=(0, 12))

    def ingresar(_evento=None):
        usuario = entry_usuario.get().strip()
        contrasena = entry_pass.get()

        if usuario == "" or contrasena == "":
            messagebox.showwarning("Datos incompletos", "Ingresa tu usuario y tu contraseña.", parent=ventana)
            return

        try:
            datos = verificar_login(usuario, contrasena)
        except Error as error:
            messagebox.showerror("Error de base de datos", str(error), parent=ventana)
            return

        if datos is None:
            messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos.", parent=ventana)
            entry_pass.delete(0, tk.END)
            return

        id_donante, nombre = datos
        ventana.destroy()
        al_ingresar(id_donante, nombre)

    tk.Button(der, text="INGRESAR", bg=AZUL, fg=BLANCO, font=("Arial", 12, "bold"),
              relief="flat", pady=8, command=ingresar).pack(fill="x")
    tk.Button(der, text="¿No tienes cuenta? Regístrate", bg=BLANCO, fg=AZUL_OSCURO,
              relief="flat", font=("Arial", 10, "underline"), cursor="hand2",
              command=lambda: abrir_registro(ventana, entry_usuario)).pack(pady=(14, 0))

    ventana.bind("<Return>", ingresar)
    entry_usuario.focus()


def validar_registro(nombre, usuario, email, carnet, ciudad, contrasena, confirmar, nacimiento):
    """Revisa los datos del formulario. Devuelve un mensaje de error o '' si todo está bien."""
    if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]{3,100}$", nombre):
        return "El nombre solo puede tener letras y espacios."
    if not re.match(r"^[a-z0-9_.]{4,30}$", usuario):
        return "El usuario debe tener de 4 a 30 caracteres: letras, números, punto o guion bajo."
    if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
        return "Ingresa un correo electrónico válido."
    if calcular_edad(nacimiento) < EDAD_MINIMA:
        return f"Debes tener al menos {EDAD_MINIMA} años para registrarte."
    if not re.match(r"^\d{5,10}( ?(LP|CB|SC|OR|PT|CH|TJ|BE|PD))?$", carnet):
        return "Carnet inválido. Ejemplo: 1234567 o 1234567 LP."
    if ciudad not in DEPARTAMENTOS:
        return "Elige uno de los 9 departamentos de Bolivia."
    if len(contrasena) < 6:
        return "La contraseña debe tener al menos 6 caracteres."
    if contrasena != confirmar:
        return "Las contraseñas no coinciden."
    return ""


def abrir_registro(padre, entry_usuario_login):
    ventana = tk.Toplevel(padre)
    ventana.title("Crear cuenta")
    ventana.geometry("780x470")
    ventana.configure(bg=BLANCO)
    ventana.resizable(False, False)
    ventana.transient(padre)
    ventana.grab_set()

    tk.Label(ventana, text="Crear cuenta", bg=BLANCO,
             font=("Arial", 15, "bold")).pack(anchor="w", padx=30, pady=(15, 6))

    cuerpo = tk.Frame(ventana, bg=BLANCO)
    cuerpo.pack(fill="x", padx=30)
    cuerpo.columnconfigure(0, weight=1, uniform="col")
    cuerpo.columnconfigure(1, weight=1, uniform="col")

    campos = {}

    def crear_campo(fila, columna, clave, texto, oculto=False):
        """Pone una etiqueta y un cuadro de texto en la cuadrícula."""
        tk.Label(cuerpo, text=texto, bg=BLANCO, font=("Arial", 10, "bold")).grid(
            row=fila * 2, column=columna, sticky="w", padx=10)
        caja = tk.Entry(cuerpo, font=("Arial", 11), show="*" if oculto else "")
        caja.grid(row=fila * 2 + 1, column=columna, sticky="ew", padx=10, pady=(2, 8), ipady=2)
        campos[clave] = caja

    # columna izquierda
    crear_campo(0, 0, "nombre", "Nombre completo *")
    crear_campo(1, 0, "usuario", "Nombre de usuario único * (4-30)")
    crear_campo(2, 0, "email", "Correo electrónico *")

    tk.Label(cuerpo, text=f"Fecha de nacimiento * (mayor de {EDAD_MINIMA} años)", bg=BLANCO,
             font=("Arial", 10, "bold")).grid(row=6, column=0, sticky="w", padx=10)
    fila_fecha = tk.Frame(cuerpo, bg=BLANCO)
    fila_fecha.grid(row=7, column=0, sticky="w", padx=10, pady=(2, 8))

    anio_actual = date.today().year
    combo_dia = ttk.Combobox(fila_fecha, values=list(range(1, 32)), width=5, state="readonly")
    combo_mes = ttk.Combobox(fila_fecha, values=MESES, width=13, state="readonly")
    combo_anio = ttk.Combobox(fila_fecha, values=list(range(anio_actual - EDAD_MINIMA, anio_actual - 101, -1)),
                              width=7, state="readonly")
    for combo, texto in ((combo_dia, "Día"), (combo_mes, "Mes"), (combo_anio, "Año")):
        combo.pack(side="left", padx=(0, 6))
        combo.set(texto)

    # columna derecha
    crear_campo(0, 1, "carnet", "Número de carnet (C.I.) *")
    tk.Label(cuerpo, text="Ciudad *", bg=BLANCO, font=("Arial", 10, "bold")).grid(
        row=2, column=1, sticky="w", padx=10)
    combo_ciudad = ttk.Combobox(cuerpo, values=DEPARTAMENTOS, state="readonly")
    combo_ciudad.grid(row=3, column=1, sticky="ew", padx=10, pady=(2, 8), ipady=2)
    crear_campo(2, 1, "contrasena", "Contraseña *", oculto=True)
    crear_campo(3, 1, "confirmar", "Confirmar contraseña *", oculto=True)

    def registrar():
        # 1. Leer lo que escribió la persona
        nombre = " ".join(campos["nombre"].get().split())
        usuario = campos["usuario"].get().strip().lower()
        email = campos["email"].get().strip()
        carnet = campos["carnet"].get().strip().upper()
        ciudad = combo_ciudad.get()
        contrasena = campos["contrasena"].get()
        confirmar = campos["confirmar"].get()
        dia, mes, anio = combo_dia.get(), combo_mes.get(), combo_anio.get()

        # 2. Revisar que no falte nada
        if (nombre == "" or usuario == "" or email == "" or carnet == "" or ciudad == ""
                or contrasena == "" or not dia.isdigit() or mes not in MESES or not anio.isdigit()):
            messagebox.showwarning("Datos incompletos", "Completa todos los campos.", parent=ventana)
            return

        # 3. Armar la fecha de nacimiento
        try:
            nacimiento = date(int(anio), MESES.index(mes) + 1, int(dia))
        except ValueError:
            messagebox.showerror("Fecha inválida", "Esa fecha de nacimiento no existe.", parent=ventana)
            return

        # 4. Validar el resto de los datos
        mensaje = validar_registro(nombre, usuario, email, carnet, ciudad,
                                   contrasena, confirmar, nacimiento)
        if mensaje != "":
            messagebox.showerror("Dato inválido", mensaje, parent=ventana)
            return

        # 5. Guardar en la base de datos
        try:
            if usuario_existe(usuario):
                messagebox.showerror("Usuario en uso", "Ese nombre de usuario ya existe.", parent=ventana)
                return
            guardar_donante(nombre, email, ciudad, contrasena,
                            nacimiento.strftime("%Y-%m-%d"), carnet, usuario)
        except Error as error:
            if error.errno == 1062:  # dato repetido
                messagebox.showerror("Dato repetido", "El carnet o el correo ya están registrados.", parent=ventana)
            else:
                messagebox.showerror("Error de base de datos", str(error), parent=ventana)
            return

        entry_usuario_login.delete(0, tk.END)
        entry_usuario_login.insert(0, usuario)
        messagebox.showinfo("Cuenta creada", "Ya puedes iniciar sesión.", parent=ventana)
        ventana.destroy()

    tk.Button(ventana, text="CREAR CUENTA", bg=AZUL, fg=BLANCO, font=("Arial", 11, "bold"),
              relief="flat", pady=8, command=registrar).pack(fill="x", padx=30, pady=(8, 0))
