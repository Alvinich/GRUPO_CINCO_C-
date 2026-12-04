# Gestión de Donantes

# Sistemas de Captación de Fondos y Gestión de Donantes: Aldeas Infantiles

En Aldeas Infantiles SOS, los sistemas de captación de fondos y gestión de donantes son el conjunto de estrategias, herramientas tecnológicas y procesos administrativos utilizados para obtener recursos económicos y mantener una relación sólida y transparente con quienes apoyan a la organización. 

El objetivo principal es tener el programa para registrar a los padrinos en el sistema financiero para proteger los fondos de niñas, niños y adolescentes a vivir en familia.

---
## Participantes del grupo 

| N° | Integrante | Rol en el Proyecto | Usuario de GitHub |
| :--- | :--- | :--- | :--- |
| 1 | Mejia Loayza Jose Daniel | Scrum Master, Developer | @JoseMejia24 |
| 2 | Mendoza Flores Grabiel Adalid | Product Owner, Developer | @RealAndres11 |
| 3 | Fabian Chuquimia Alvaro Marvin | Developer | @Alvinich |
| 4 | Cori Copa Cristian Josue | Líder de Documentación, Developer | @josuecoricopa |
| 5 | Alcoreza Mamani Pablo Sebastian | Snakero, Developer | @Sebas160710 |
| 5 | Alcoreza Mamani Pablo Sebastian | Snikero, Developer | @Sebas160710 |

## Instalación paso a paso (Windows + MySQL Workbench + Python + aplicaciones)

## Requisitos previos 

Asegúrese de tener instaladas las siguientes herramientas en su equipo:
* **VisualCode (que tenga la ultima actualizacion para luego instalar)
* **Python 3.14.10 (marque la opción *"Add Python to PATH"* durante la instalación o desde google buscando la version la 3.14.10 y elija la version de Windows 64 bits).
* **MySQL Server** y **MySQL Workbench** (marque la version 8.0) (puede instalarlos juntos mediante el *MySQL Installer for Windows* y crea un server para que haga conexion con Python).
* **Git** (Es necesario para clonar el repositorio).
* **HTML** (Es la interfaz para las pantallas y ya viene instalado desde la instalacion de Python)

### Pasos para instalar el proyecto del repositorio git hub

## Paso 1 clonar el proyecto 
* **Opción A — con Git:**
  Ubíquese en la carpeta donde desea guardar sus proyectos y ejecute: 
  # Pasos a seguir desde la terminal Visual Code
  git init -- inicia el Git hub
  ```bash
  git clone https://github.com/Alvinich/GRUPO_CINCO_C-.git
  ```
  git cd GRUPO_CINCO_C- --para entrar a la carpeta 

* **Opción B — sin Git:**
  En la página del repositorio presione **Code** → **Download ZIP**, descomprima el archivo.

Ya agregado los archivos su estructura principal debe quedar así:

```text
GRUPO_CINCO_C-\
├── base_de_datos\
│   └── ddbb.donaciones.sql
├── BITACORA.md
├── compromiso.py
├── conexion1.py
├── main.py
├── pagos.py
├── programa.py
├── README.md
└── reporte.py
```
### 2. Iniciar MySQL e instalar dependencias de Python

1. Asegúrese de que el servicio de *MySQL* esté activo en su equipo y abra *MySQL Workbench* iniciando sesión en su conexión local (localhost, usuario root).
eso puede editar en el archivo conexion1.py para hacer la conexion a la base de datos 
# scrip para cambiar la parte del codigo 
primero busque en el codigo al principio la parte conectar , debe encontrarse asi 
```python
def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="tu_contraseña_aqui",
        database="donaciones",
        port=3306,
        use_pure=True,
    )
```
Y la parte "tu_contraseña_aqui" coloca su contraseña que creo su servidor y asi podra hacer la conexion .
2. Abra una terminal (CMD o PowerShell) dentro de la carpeta del proyecto e instale las librerías necesarias de Python:
   bash
   pip install mysql-connector-python
es importante instalar esta libreria para hacer la conexion

## ¿Qué hace ?

- **Registrar** donantes con nombre, correo, país y contraseña.
- **Ver** los donantes en una tabla.
- **Editar** un donante al seleccionarlo en la tabla.
- **Eliminar** el donante seleccionado, previa confirmación.
- **Buscar** por texto y **filtrar** nombre , id y correo electronico (gmail).

El **tipo de donante** se asigna automáticamente según la ciudad:

| Departamento | Tipo |
|---|---|
| Cualquier otro de la lista

## Archivos.

| Archivo | Función |
|---|---|
| `main.py` | La interfaz: formulario, tabla, botones y validaciones. |
| `conexion.py` | La comunicación con MySQL: listar, guardar y eliminar donantes. |

## ¿Cómo funciona?

1. El usuario usa la ventana (`main.py`).
2. `main.py` llama a las funciones de `conexion.py`.
3. `conexion1.py` ejecuta la consulta en la base de datos `donaciones`.
4. La tabla de la ventana muestra los datos.

## Requisitos

- Python 3
- Servidor MySQL en ejecución (puerto 3306)
- Conector de MySQL para Python:

```bash
pip install mysql-connector-python
```

## Base de datos

La aplicación usa la base de datos `donaciones` y la tabla `donante`, con estos datos principales:

| Campo | Descripción |
|---|---|
| `id_donante` | Identificador del donante |
| `nombre` | Nombre completo |
| `email` | Correo electrónico |
| `ciudad` | ciudad |

La tabla también debe permitir guardar la contraseña, según lo definido en `conexion.py`.

## Cómo ejecutarlo

1. Inicia en el sistema.
2. Verifica que existan la base de datos y la tabla.
3. En `conexion1.py`, coloca tu usuario y contraseña .
4. Ejecuta:

```bash
python main.py.
```

## Cómo usarlo

| Acción | Pasos |
|---|---|
| Registrar | Llena el formulario y presiona **Guardar Datos**. |
| Editar | Selecciona un donante, cambia los datos y presiona **Guardar Cambios**. La nueva contraseña es opcional. |
| Eliminar | Selecciona un donante y presiona **Eliminar Seleccionado**. |
| Buscar | Escribe en el buscador o elige un tipo. |
| Limpiar formulario | Presiona **Cancelar** o **+ Nuevo Donante**. |
| Recargar la tabla | Presiona **Actualizar**. |
