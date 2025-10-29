IF NOT EXISTS(SELECT * FROM sys.databases WHERE name='muebles_db')
BEGIN
    CREATE DATABASE muebles_db;
    PRINT 'Base de datos muebles_db creada correctamente';
END
GO

USE muebles_db;
GO

IF NOT EXISTS(SELECT * FROM sys.tables WHERE name='muebles')
BEGIN
    CREATE TABLE muebles (
        id INT PRIMARY KEY IDENTITY(1,1),
        codigo NVARCHAR(50) NOT NULL UNIQUE,
        nombre NVARCHAR(50) NOT NULL,
        categoria NVARCHAR(50) NOT NULL,
        material NVARCHAR(50),
        precio DECIMAL(10,2) NOT NULL,
        stock INT DEFAULT 0,
        fecha_creacion DATETIME2 DEFAULT GETDATE(),
        activo BIT DEFAULT 1
    );

    INSERT INTO muebles (codigo, nombre, categoria, material, precio, stock, activo) VALUES
    ('MUE-001', 'Mesa de comedor', 'Mesas', 'Madera', 250.00, 10, 1),
    ('MUE-002', 'Silla ergonómica', 'Sillas', 'Metal y tela', 120.00, 25, 1),
    ('MUE-003', 'Estantería modular', 'Estanterías', 'MDF', 180.00, 8, 1),
    ('MUE-004', 'Sofá 3 plazas', 'Sofás', 'Cuero', 600.00, 5, 1);

    PRINT 'Tabla y datos de muebles creados correctamente';
END
GO
