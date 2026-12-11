# Gestión de Donantes

# Sistemas de Captación de Fondos y Gestión de Donantes: Aldeas Infantiles

En Aldeas Infantiles SOS, los sistemas de captación de fondos y gestión de donantes son el conjunto de estrategias, herramientas tecnológicas y procesos administrativos utilizados para obtener recursos económicos y mantener una relación sólida y transparente con quienes apoyan a la organización. 

El objetivo principal es tener el programa para registrar a los padrinos en el sistema ya que sus donaciones sean transparentes y los fondos sean reales para las niñas, niños y adolescentes a vivir en familia.

---
## Participantes del grupo 

| N° | Integrante | Rol en el Proyecto | Usuario de GitHub |
| :--- | :--- | :--- | :--- |
| 1 | Mejia Loayza Jose Daniel | Scrum Master, Developer | @JoseMejia24 |
| 2 | Mendoza Flores Grabiel Adalid | Product Owner, Developer | @RealAndres11 |
| 3 | Fabian Chuquimia Alvaro Marvin | Developer | @Alvinich |
| 4 | Cori Copa Cristian Josue | Líder de Documentación, Developer | @josuecoricopa |
| 5 | Alcoreza Mamani Pablo Sebastian | Snakero, Developer | @Sebas160710 |

### Instalación paso a paso (Windows + MySQL Workbench + Python + aplicaciones)

## Requisitos previos 

Asegúrese de tener instaladas las siguientes herramientas en su equipo:
* **VisualCode (que tenga la ultima actualizacion para luego instalar)
* **Python 3.14.10 (marque la opción *"Add Python to PATH"* durante la instalación o desde google buscando la version la 3.14.10 y elija la version de Windows 64 bits).
* **MySQL Server** y **MySQL Workbench** (marque la version 8.0) (puede instalarlos juntos mediante el *MySQL Installer for Windows* y crea un server para que haga conexion con Python).
* **Git** (Es necesario para clonar el repositorio).
* **tkinter** (Es la interfaz para las pantallas y ya viene instalado desde la instalacion de Python)
* **tkcalendar** (Es que muestra un calendario)

# Pasos para instalar el proyecto del repositorio git hub

## Paso 1 clonar el proyecto 
* **Opción A — con Git:**
  Ubíquese en la carpeta donde desea guardar sus proyectos y ejecute: 
  ### Pasos a seguir desde la terminal Visual Code
  git init -- inicia el Git hub
  ```bash
  git clone https://github.com/Alvinich/GRUPO_CINCO_C-.git
  ```
  si no estas dentro de la carpeta selecciona este paso
  cd GRUPO_CINCO_C- --para entrar a la carpeta 

* **Opción B — sin Git:**
  En la página del repositorio presione **Code** → **Download ZIP**, descomprima el archivo.

Ya agregado los archivos su estructura principal debe quedar así:

GRUPO_CINCO_C-\
├── base_de_datos\
│   ├── datos.sql
│   └── ddbb.donaciones.sql
├── BITACORA.md
├── README.md
├── compromiso.py
├── conexion1.py
├── graficas.py
├── login.py
├── logo.png
├── main.py
├── programa.py
└── reporte.py

## 2. Iniciar MySQL e instalar dependencias de Python

1. Asegúrese de que el servicio de *MySQL* esté activo en su equipo y abra *MySQL Workbench* iniciando sesión en su conexión local (localhost, usuario root).
eso puede editar en el archivo conexion1.py para hacer la conexion a la base de datos 
2. Abre MySQL Workbench y haz doble clic en tu conexión local (por ejemplo, Local instance MySQL80).
3. En el menú superior, ve a File → Open SQL Script...
4. Busca y selecciona los archivo .sql (ddbb.donaciones.sql y datos.sql(10 datos para rellenar))Ejecutar el script completo.
6. Asegúrate de no tener ningún texto seleccionado (si hay algo marcado en azul, Workbench solo ejecutará esa parte).
7. Haz clic en el ícono del rayo amarillo (arriba de la pestaña del código) o presiona Ctrl + Shift + Enter y espera a que termine de correr y revisa el panel inferior (Action Output) para confirmar que las líneas terminen con una marca verde (✓).
9. Ver la base de datos en el panel izquierdo
10. Mira el panel Schemas a la izquierda.
11. Haz clic en el ícono de actualizar (dos flechas formando un círculo, arriba de SCHEMAS).
12. Despliega tu base de datos y su carpeta Tables para ver todas las tablas cargadas.

### script para conectar a la base de datos

primero buscar en el codigo al principio del archivo conexion1.py y que esta la parte (def conectar()) , debe encontrarse asi :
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

## Cómo ejecutarlo

1. Inicia en el sistema sea en la consola windows o la terminal powershell.
2. Verifica que existan la base de datos y la tablas .
3. En `conexion1.py`, coloca tu usuario y contraseña .
4. Ejecuta:
```bash
python main.py
```
## Cómo usarlo

La pantalla de registros

| Acción | Pasos |
|---|---|
| Registrar | Llena el formulario y presiona **Guardar Datos**. |
| Editar | Selecciona un donante, cambia los datos y presiona **Guardar Cambios**. La nueva contraseña es opcional. |
| Eliminar | Selecciona un donante y presiona **Eliminar Seleccionado**. |
| Buscar | Escribe en el buscador o elige un tipo. |
| Limpiar formulario | Presiona **Cancelar** o **+ Nuevo Donante**. |
| Recargar la tabla | Presiona **Actualizar**. |

Nota: Puede descargar el archivo datos.sql para ya tener los datos 

## ¿Qué hace el programa ?

- **Registrar** donantes con nombre, correo, país y contraseña.
- **Ver** los donantes en una tabla.
- **Editar** un donante al seleccionarlo en la tabla.
- **Eliminar** el donante seleccionado, previa confirmación.
- **Buscar** por texto y **filtrar** nombre , id y correo electronico (gmail).

El **donante** se asigna el departamento:

| Departamento | Tipo |
|---|---|
| La Paz , Cochabamba , Chuquisaca , Pando , Beni , Santa Cruz , Oruro , Potosi y Tarija 

## Archivos.

| Archivo | Función |
|---|---|
| `main.py` | La interfaz:formulario de registros, botones de  validaciones, eliminacionar , modificar y registrar. |
| `programa.py` | La interfaz: un pequeño formulario que aldea donara. |
| `conexion.py` | La comunicación con MySQL: listar, guardar y eliminar donantes. |


## ¿Cómo funciona?

1. El usuario usa la ventana (`main.py`).
2. `main.py` llama a las funciones de `conexion.py`.
3. `conexion1.py` ejecuta la consulta en la base de datos `donaciones`.
4. La tabla de la ventana muestra los datos.

## Base de datos

La aplicación usa la base de datos `donaciones` y la tabla `donante`, con estos datos principales:

| Campo | Descripción |
|---|---|
| `id_donante` | Identificador del donante |
| `nombre` | Nombre completo |
| `email` | Correo electrónico |
| `ciudad` | ciudad |

La tabla también debe permitir guardar la contraseña, según lo definido en `conexion.py`.
