
USE donaciones;

ALTER TABLE donante
    ADD COLUMN usuario VARCHAR(30) UNIQUE,
    ADD COLUMN fecha_nacimiento DATE,
    ADD COLUMN carnet VARCHAR(20) UNIQUE;
