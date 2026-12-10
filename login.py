import os
import re
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from mysql.connector import Error

from conexion1 import guardar_donante, usuario_existe, verificar_login

AZUL = "#00A0D6"
AZUL_OSCURO = "#0084B4"
PANEL = "#0084B4"      # azul del panel lateral
CELESTE = "#E6F6FC"
BLANCO = "white"
GRIS_TEXTO = "#333333"

CIUDADES = (  # los 9 departamentos de Bolivia
    "Beni", "Chuquisaca", "Cochabamba", "La Paz", "Oruro",
    "Pando", "Potosí", "Santa Cruz", "Tarija",
)
MESES = (
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
)
EDAD_MINIMA = 18
# Carnet boliviano: 5-10 dígitos, complemento opcional (ej. 1A) y extensión opcional (ej. LP)
PATRON_CARNET = r"^\d{5,10}(-[0-9][A-Z])?( ?(LP|CB|SC|OR|PT|CH|TJ|BE|PD))?$"


def calcular_edad(nacimiento, hoy=None):
    hoy = hoy or date.today()
    return hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))


def cargar_logo(reduccion=1):
    """Carga logo.png (misma carpeta que los .py) reducido 'reduccion' veces. None si no existe."""
    try:
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
        img = tk.PhotoImage(file=ruta)
        return img.subsample(reduccion) if reduccion > 1 else img
    except tk.TclError:
        return None


def abrir(padre, al_ingresar, al_cerrar):
    """Muestra el login. al_ingresar(id_donante, nombre) se llama si las credenciales son correctas."""
    ventana = tk.Toplevel(padre)
    ventana.title("Iniciar sesión - Aldeas Infantiles SOS")
    ventana.geometry("820x480")
    ventana.configure(bg=BLANCO)
    ventana.resizable(False, False)
    ventana.protocol("WM_DELETE_WINDOW", al_cerrar)

    # ===== LADO IZQUIERDO - AZUL CON LOGO =====
    izq = tk.Frame(ventana, bg=PANEL, width=360)
    izq.pack(side="left", fill="y")
    izq.pack_propagate(False)
    logo = cargar_logo(2)
    if logo:
        etiqueta_logo = tk.Label(izq, image=logo, bg=PANEL)
        etiqueta_logo.image = logo
        etiqueta_logo.pack(pady=(45, 8))
    tk.Label(izq, text="ALDEAS INFANTILES SOS", bg=PANEL, fg=BLANCO,
             font=("Arial", 13, "bold")).pack()
    tk.Label(izq, text="Bienvenido\nde nuevo", bg=PANEL, fg=BLANCO,
             font=("Arial", 24, "bold"), justify="left").pack(anchor="w", padx=25, pady=(30, 10))
    tk.Label(izq, text="Ingresa con tu nombre de usuario y contraseña para gestionar donantes, compromisos y reportes.",
             bg=PANEL, fg=CELESTE, font=("Arial", 11), justify="left",
             wraplength=310).pack(anchor="w", padx=25)

    # ===== LADO DERECHO =====
    der = tk.Frame(ventana, bg=BLANCO)
    der.pack(side="right", fill="both", expand=True, padx=40, pady=30)

    tk.Label(der, text="Iniciar sesión", bg=BLANCO, font=("Arial", 18, "bold")).pack(anchor="w")
    tk.Label(der, text="Usa la cuenta con la que te registraste como donante.", bg=BLANCO,
             fg="#666666", font=("Arial", 10)).pack(anchor="w", pady=(2, 18))

    tk.Label(der, text="Nombre de usuario", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w")
    entry_usuario = tk.Entry(der, font=("Arial", 11))
    entry_usuario.pack(fill="x", ipady=4, pady=(2, 12))

    tk.Label(der, text="Contraseña", bg=BLANCO, font=("Arial", 10, "bold")).pack(anchor="w")
    entry_pass = tk.Entry(der, font=("Arial", 11), show="*")
    entry_pass.pack(fill="x", ipady=4, pady=(2, 6))

    mostrar = tk.BooleanVar(value=False)
    tk.Checkbutton(der, text="Mostrar contraseña", variable=mostrar, bg=BLANCO,
                   command=lambda: entry_pass.config(show="" if mostrar.get() else "*")
                   ).pack(anchor="w", pady=(0, 12))

    def ingresar(_event=None):
        usuario_txt = entry_usuario.get().strip()
        contrasena = entry_pass.get()
        if not usuario_txt or not contrasena:
            messagebox.showwarning("Datos incompletos", "Ingresa tu usuario y tu contraseña.", parent=ventana)
            return
        try:
            usuario = verificar_login(usuario_txt, contrasena)
        except Error as error:
            messagebox.showerror("Error de base de datos", str(error), parent=ventana)
            return
        if usuario is None:
            messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos.", parent=ventana)
            entry_pass.delete(0, tk.END)
            return
        id_donante, nombre = usuario
        ventana.destroy()
        al_ingresar(id_donante, nombre)

    tk.Button(der, text="INGRESAR", bg=AZUL, fg=BLANCO, font=("Arial", 12, "bold"),
              relief="flat", pady=8, command=ingresar).pack(fill="x")
    tk.Button(der, text="¿No tienes cuenta? Regístrate", bg=BLANCO, fg=AZUL_OSCURO,
              relief="flat", font=("Arial", 10, "underline"), cursor="hand2",
              command=lambda: abrir_registro(ventana, entry_usuario)).pack(pady=(14, 0))

    ventana.bind("<Return>", ingresar)
    entry_usuario.focus()


def abrir_registro(padre, entry_usuario_login):
    win = tk.Toplevel(padre)
    win.title("Crear cuenta")
    win.geometry("780x470")
    win.configure(bg=BLANCO)
    win.resizable(False, False)
    win.transient(padre)
    win.grab_set()

    tk.Label(win, text="Crear cuenta", bg=BLANCO,
             font=("Arial", 15, "bold")).pack(anchor="w", padx=30, pady=(15, 6))

    cuerpo = tk.Frame(win, bg=BLANCO)
    cuerpo.pack(fill="x", padx=30)
    cuerpo.columnconfigure(0, weight=1, uniform="col")
    cuerpo.columnconfigure(1, weight=1, uniform="col")
    campos = {}

    def margen(col):
        return (0, 12) if col == 0 else (12, 0)

    def etiqueta(fila, col, texto):
        tk.Label(cuerpo, text=texto, bg=BLANCO, font=("Arial", 10, "bold")).grid(
            row=fila * 2, column=col, sticky="w", padx=margen(col))

    def campo(fila, col, clave, texto, oculto=False):
        etiqueta(fila, col, texto)
        e = tk.Entry(cuerpo, font=("Arial", 11), show="*" if oculto else "")
        e.grid(row=fila * 2 + 1, column=col, sticky="ew", padx=margen(col), pady=(2, 8), ipady=2)
        campos[clave] = e

    # ----- columna izquierda -----
    campo(0, 0, "nombre", "Nombre completo *")
    campo(1, 0, "usuario", "Nombre de usuario único * (4-30)")
    campo(2, 0, "email", "Correo electrónico *")

    hoy = date.today()
    etiqueta(3, 0, f"Fecha de nacimiento * (mayor de {EDAD_MINIMA} años)")
    fila_fecha = tk.Frame(cuerpo, bg=BLANCO)
    fila_fecha.grid(row=7, column=0, sticky="w", pady=(2, 8))
    combo_dia = ttk.Combobox(fila_fecha, values=[str(d) for d in range(1, 32)], width=5, state="readonly")
    combo_mes = ttk.Combobox(fila_fecha, values=MESES, width=13, state="readonly")
    combo_anio = ttk.Combobox(fila_fecha, values=[str(a) for a in range(hoy.year - EDAD_MINIMA, hoy.year - 101, -1)],
                              width=7, state="readonly")
    for combo, texto in ((combo_dia, "Día"), (combo_mes, "Mes"), (combo_anio, "Año")):
        combo.pack(side="left", padx=(0, 6))
        combo.set(texto)

    # ----- columna derecha -----
    campo(0, 1, "carnet", "Número de carnet (C.I.) *")
    etiqueta(1, 1, "Ciudad *")
    combo_ciudad = ttk.Combobox(cuerpo, values=CIUDADES, state="readonly")  # solo se puede elegir de la lista
    combo_ciudad.grid(row=3, column=1, sticky="ew", padx=margen(1), pady=(2, 8), ipady=2)
    campo(2, 1, "contrasena", "Contraseña *", oculto=True)
    campo(3, 1, "confirmar", "Confirmar contraseña *", oculto=True)

    def registrar():
        nombre = " ".join(campos["nombre"].get().split())
        usuario = campos["usuario"].get().strip().lower()
        email = campos["email"].get().strip()
        carnet = campos["carnet"].get().strip().upper()
        ciudad = combo_ciudad.get().strip()
        contrasena = campos["contrasena"].get()
        dia, mes, anio = combo_dia.get(), combo_mes.get(), combo_anio.get()

        if (not nombre or not usuario or not email or not carnet or not ciudad or not contrasena
                or not dia.isdigit() or mes not in MESES or not anio.isdigit()):
            messagebox.showwarning("Datos incompletos", "Completa todos los campos.", parent=win)
            return
        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]{3,100}$", nombre):
            messagebox.showerror("Nombre inválido", "El nombre completo no puede contener números ni símbolos.", parent=win)
            return
        if not re.match(r"^[a-z0-9_.]{4,30}$", usuario):
            messagebox.showerror(
                "Usuario inválido",
                "El usuario debe tener entre 4 y 30 caracteres: letras, números, punto o guion bajo, sin espacios.",
                parent=win)
            return
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
            messagebox.showwarning("Correo inválido", "Ingresa un correo electrónico válido.", parent=win)
            return
        try:
            nacimiento = date(int(anio), MESES.index(mes) + 1, int(dia))
        except ValueError:
            messagebox.showerror("Fecha inválida", "La fecha de nacimiento no existe. Revisa día, mes y año.", parent=win)
            return
        if calcular_edad(nacimiento) < EDAD_MINIMA:
            messagebox.showerror("Solo mayores de edad",
                                 f"Debes tener al menos {EDAD_MINIMA} años para registrarte.", parent=win)
            return
        if not re.match(PATRON_CARNET, carnet):
            messagebox.showerror(
                "Carnet inválido",
                "Ingresa solo el número de carnet (5 a 10 dígitos). Puedes añadir la extensión, por ejemplo 1234567 LP.",
                parent=win)
            return
        if ciudad not in CIUDADES:
            messagebox.showerror("Ciudad inválida", "Elige uno de los 9 departamentos de Bolivia.", parent=win)
            return
        if len(contrasena) < 6:
            messagebox.showwarning("Contraseña débil", "Usa al menos 6 caracteres.", parent=win)
            return
        if contrasena != campos["confirmar"].get():
            messagebox.showwarning("No coinciden", "Las contraseñas no coinciden.", parent=win)
            return

        try:
            if usuario_existe(usuario):
                messagebox.showerror("Usuario en uso", "Ese nombre de usuario ya existe. Elige otro.", parent=win)
                return
            guardar_donante(nombre, email, ciudad, contrasena,
                            fecha_nacimiento=nacimiento.strftime("%Y-%m-%d"),
                            carnet=carnet, usuario=usuario)
        except Error as error:
            clave_dup = str(error).lower().split("for key")[-1]
            if getattr(error, "errno", None) == 1062:
                if "carnet" in clave_dup:
                    messagebox.showerror("Carnet repetido", "Ese número de carnet ya está registrado.", parent=win)
                elif "usuario" in clave_dup:
                    messagebox.showerror("Usuario en uso", "Ese nombre de usuario ya existe. Elige otro.", parent=win)
                else:
                    messagebox.showerror("Correo repetido", "Ya existe una cuenta con ese correo.", parent=win)
            elif getattr(error, "errno", None) == 1054:
                messagebox.showerror(
                    "Base de datos sin actualizar",
                    "A la tabla donante le faltan las columnas usuario, fecha_nacimiento y carnet.\n"
                    "Agrégalas con el ALTER TABLE indicado en el README.", parent=win)
            else:
                messagebox.showerror("Error de base de datos", str(error), parent=win)
            return
        entry_usuario_login.delete(0, tk.END)
        entry_usuario_login.insert(0, usuario)
        messagebox.showinfo("Cuenta creada", "Ya puedes iniciar sesión.", parent=win)
        win.destroy()

    tk.Button(win, text="CREAR CUENTA", bg=AZUL, fg=BLANCO, font=("Arial", 11, "bold"),
              relief="flat", pady=8, command=registrar).pack(fill="x", padx=30, pady=(8, 0))
