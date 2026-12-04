# BITÁCORA DEL PROYECTO - GRUPO CINCO C++
**Proyecto:** Sistema de captacion de fondos y gestion de donantes para ALDEAS INFANTILES SOS
**Integrantes:** [●	MEJIA LOAYZA JOSE DANIEL
(Scrum Master, Développer)
●	 MENDOZA FLORES GRABIEL ADALID
(Producte Ower, Développer)
●	 FABIAN CHUQUIMIA ALVARO MARVIN
(Développer)
●	  CORI COPA CRISTIAN JOSUE
(Líder de Documentación, Développer)
●	 ALCOREZA MAMANI PABLO SEBASTIAN
(Snakero, Développer)
# BITACORA 12/11/26
# Actividades realizadas:
- Creamos la base de datos del proyecto ALDEAS INFANTILES SOS.
usamos como guia los pasos que nos recomnedo el Ing. Ruben Gonzalo Soria Soria
- Analisis y diseño 
- Diagrama E-R
- Implementacion en Sql 
- Normalizacion 
- Integridad de datos 
- Despues identificamos las entidades principales de nuestro sistema.
y subimos el archivo en drive:https://drive.google.com/drive/folders/1ss9CxJsHu186sJVGiWYqw-rslJNErwz1?usp=sharing
**conclusion:** Base de datos creada y entidades definidas.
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
## BITACORA 13/11/26
hoy presentamos los proyectos a los ingenieros mostrando y le mostramos un avance de las pantallas, los ingenieros nos recomendaron que la base de datos tiene que estar 
conectado con el sistema y por ende ese paso esta programada para la proxima clase
## CONCLUSION 
presentacion del avance y propuestas de mejora 
## BITACORA 19/11/26
Hoy en fundamentos de bases de datos se avanzo en la integridad de datos e implementamos la conexion con la base de datos creamos dos carpetas nuevas para nuestro repositoio (conexion1.py y main.py)
Despues el readme de como levantar nuestro sistema  detallando cada paso.
Ordenamos nuestras carpetas para que cada modificacion que hagamos se vea en las distintas carpetas.
## CONCLUSION 
Mejora del sistema de bases de datos y avanza en el proyecto.
mejor organizacion de carperta de nuestro sistema .
## BITACORA 20/11/26
hoy trabajamos la valiacion del sistema en fundamentos de base de datos aunq nos va bien por ahora necesitamos 
mejorar mas las pantallas y hacer las propuestar para la proximas pantallas
## Conclusion
carpetas de (conecion.py - main.py) funcionando y mejora en proceso con las propuestas de mas pantallas
## BITACORA 26/11/26
lo que hicimos hoy fue mostrar el avance de la bitacora al los ingenieros y despues de la exposicion entre
el grupo creamos 2 pantallas mas para nuestro proyecto integrando la parte de matematicas a una de esas pantallas pero esas pantallas tienen que mejorar
## Conclusion
presentaciond el programa y creacion de dos pantallas mas implementando la parte de matematicas
## BITACORA 27/11/26
en este dia lo que hiciomos fue mejorar las panatallas anteriores y prepararlo para la expocision que tenemos en proyecto integrador 
y ya presentando nuestro programa tenemos indicaciones de nuestra ingeniera donde nos indica que tenemos que tener tablas en la parte de reportes con 
la conexion de matematicas
## Conclusion
propuesta y averiguacion de como hacer las tablas segun lo pedido por la ingeniera para la proxima clase 
## BITACORA 03/12/26
En esta semana teníamos programada la presentación del proyecto final. Sin embargo, antes de la entrega nos faltaba mejorar el README y la bitácora, por lo que en la tarde nos reunimos con los compañeros para corregir la redacción, ordenar los avances y dejar el documento listo para la presentación.
## Conclusion
Cierre y revisión final del proyecto, con el README y la bitácora actualizados para la presentación final.
## BITACORA 04/12/26
El dia de hoy se hizo la actualizacion de las pantalla reporte 
y tambien se hizo la actualizacion del readme segun las instrucciones del ingeniero 
## CONCLUSION 
Cierre y revion final del proyecto, con README y actualizacion de la pantalla reporte.
