📦 NexoBodega

Aplicación de escritorio para gestionar el inventario de una bodega, desarrollada en Python con interfaz gráfica Tkinter y base de datos Oracle. Permite controlar productos, registrar entradas y salidas de stock, llevar un historial de movimientos y exportar reportes.

✨ Funcionalidades

Inicio de sesión y registro de usuarios
Contraseñas almacenadas como hash SHA-256.
Confirmación de cuenta con código de verificación de 6 caracteres, enviado por correo (SMTP). Si el envío por correo no está configurado, el código se muestra en pantalla.
Se crea automáticamente un usuario administrador por defecto.

Roles de usuario

admin: puede crear, editar y eliminar productos.
usuario: modo solo consulta.

Gestión de productos: ID, nombre, código de producto, cantidad y estado.
Estado automático según stock

🛠️ Tecnologías

Python
Tkinter (interfaz gráfica, incluido con Python)
python-oracledb (conexión a Oracle)
Oracle Database (XE) y SQL Developer
