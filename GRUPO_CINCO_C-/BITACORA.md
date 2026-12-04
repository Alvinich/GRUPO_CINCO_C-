
# BITÁCORA DEL PROYECTO - GRUPO CINCO C++
**Proyecto:** Sistema de captacion de fondos y gestion de donantes para ALDEAS INFANTILES SOS
**Integrantes:** [●	MEJIA LOAYZA JOSE DANIEL
(Scrum Master, Développer)
●	 MENDOZA FLORES GRABIEL ADALID
(Producte Ower,Développer)
●	 FABIAN CHUQUIMIA ALVARO MARVIN
(Développer)
●	  CORI COPA CRISTIAN JOSUE
(Líder de Documentación, Développer)
●	 ALCOREZA MAMANI PABLO SEBASTIAN
(Développer)
# BITACORA 12/11/26
**Actividades realizadas:**
- Creamos la base de datos del proyecto ALDEAS INFANTILES SOS. con los pasos del Ing. Rube Gonzalo Soria Soria
- analisis y diseño
- diagrama entidad relacion
- implementacion SQL
- Normalizacion
- Identificamos las entidades principales de nuestro sistema.

**Resultado:** Base de datos creada y entidades definidas.
## BITACORA 13/11/26
creamos las relaciones en miro de la base de datos de nuestro proyecto averiguamos como entraria la base de datos en las pantallas 
y definimos el trabajo de cadaintegrante del equipo
CREATE DATABASE donaciones;
USE donaciones;
CREATE TABLE donante (
    id_donante INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    departamento VARCHAR(50),
    contrasena VARCHAR(50)
);

CREATE TABLE programa (
    id_programa INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    aldea VARCHAR(100)
);

CREATE TABLE metodo_pago (
    id_metodo INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL,      -- QR, billetera móvil, tarjeta, transferencia
    pasarela VARCHAR(50)
);

CREATE TABLE compromiso (
    id_compromiso INT PRIMARY KEY AUTO_INCREMENT,
    id_donante INT NOT NULL,
    id_programa INT NOT NULL,
    monto DECIMAL(10,2) NOT NULL,
    frecuencia ENUM('unico','mensual','anual') NOT NULL,
    fecha_inicio DATE NOT NULL,
    estado ENUM('activo','pausado','cancelado') DEFAULT 'activo',
    FOREIGN KEY (id_donante) REFERENCES donante(id_donante),
    FOREIGN KEY (id_programa) REFERENCES programa(id_programa)
);

CREATE TABLE pago (
    id_pago INT PRIMARY KEY AUTO_INCREMENT,
    id_compromiso INT NOT NULL,
    id_metodo INT NOT NULL,
    monto DECIMAL(10,2) NOT NULL,
    fecha DATE NOT NULL,
    estado ENUM('pendiente','exitoso','fallido') DEFAULT 'pendiente',
    comprobante VARCHAR(100) UNIQUE,
    conciliado BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (id_compromiso) REFERENCES compromiso(id_compromiso),
    FOREIGN KEY (id_metodo) REFERENCES metodo_pago(id_metodo)
);

CREATE TABLE reporte (
    id_reporte INT PRIMARY KEY AUTO_INCREMENT,
    id_programa INT NOT NULL,
    id_donante INT NOT NULL,
    fecha DATE NOT NULL,
    contenido TEXT,
    FOREIGN KEY (id_programa) REFERENCES programa(id_programa),
    FOREIGN KEY (id_donante) REFERENCES donante(id_donante)
);
# conclusion 
base de datos creada y creacion de la realcion de las entidades en MIRO
## BITACORA 19/11/26
Hoy en fundamentos de bases de datos se avanzo en la integridad de datos e implementamos la conexion con la base de datos creamos dos carpetas nuevas para nuestro repositoio (conexion1.py y main.py)
Despues el readme de como levantar nuestro sistema  detallando cada paso.
Ordenamos nuestras carpetas para que cada modificacion que hagamos se vea en las distintas carpetas.
## CONCLUSION 
Mejora del sistema de bases de datos y avanza en el proyecto.
mejor organizacion de carperta de nuestro sistema .
## BITACORA 20/11/26
hoy trabajamos la valiacion del sistema en fundamentos de base de datos 
el sistema funciona pero falta corregir las condiciones de los usuarios y que el sistema no pueda registrar 
usuarios inexistentes y con errores en los campos y discutimos con el equipo como mejorarlo
## conclusion 
identificacion de las fallas y discucion de mejora para prospera solucion
## BITACORA 26/11/26
lo que hicimos hoy fue mostrar el avance de la bitacora al los ingenieros y despues de la exposicion entre
el grupo creamos 2 pantallas mas para nuestro proyecto integrando la parte de matematicas a una de esas pantallas.
## conclusion 
presentacion de proyecto y avance del sistema con relacion a la materia de matematicas 
## BITACORA 27/11/26 
El dia de hoy estamos preparando nuestros proyectos y definiendo como mejorarlo y preparandolo para la exposicion del dia de hoy.
mejorando algunas cosas de la base de datos y corrigiendo lo que nos dijo el ingeniero con la bitacora y el sistema 
## conclusion
afinacion del sistema con recomendacion del ingeniero y preparacion del sistema para presentacion en la parte de matematicasgit
## BITACORA 03/12/26
En esta semana teníamos programada la presentación del proyecto final. 
Sin embargo, antes de la entrega nos faltaba mejorar el README y la bitácora, 
por lo que en la tarde nos reunimos con los compañeros para corregir la redacción, 
ordenar los avances y dejar el documento listo para la presentación.

## Conclusion
Cierre y revisión final del proyecto, con el README y la bitácora actualizados para la presentación final.