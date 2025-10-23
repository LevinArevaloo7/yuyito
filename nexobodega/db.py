import oracledb
from tkinter import messagebox

def crear_conexion():
    try:
        return oracledb.connect(
            user="yuyito",
            password="1234",
            dsn="localhost/xepdb1"
        )
    except oracledb.Error as e:
        messagebox.showerror("Error de conexión", f"No se pudo conectar a la base de datos.\n{e}")
        return None

def crear_admin_por_defecto(conn, usuario='admin', correo='admin@gmail.com', contrasena_hashed=''):
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM USUARIOS WHERE USUARIO = :1", (usuario,))
        if cur.fetchone()[0] == 0:
            cur.execute("""
                INSERT INTO USUARIOS (USUARIO, CONTRASENA, CORREO, ROL, CONFIRMADO)
                VALUES (:1, :2, :3, 'admin', 1)
            """, (usuario, contrasena_hashed, correo))
            conn.commit()
        cur.close()
    except Exception as e:
        print("crear_admin_por_defecto:", e)

def crear_usuario(cursor, usuario, correo, contrasena_hashed, rol='usuario'):
    cursor.execute("""
        INSERT INTO USUARIOS (USUARIO, CONTRASENA, CORREO, ROL, CONFIRMADO)
        VALUES (:1, :2, :3, :4, 0)
    """, (usuario, contrasena_hashed, correo, rol))
    cursor.connection.commit()

def confirmar_usuario(cursor, usuario):
    cursor.execute("UPDATE USUARIOS SET CONFIRMADO = 1 WHERE USUARIO = :1", (usuario,))
    cursor.connection.commit()

def obtener_usuario_por_credenciales(cursor, usuario, contrasena_hashed):
    cursor.execute("SELECT ID, USUARIO, ROL, CONFIRMADO FROM USUARIOS WHERE USUARIO = :1 AND CONTRASENA = :2",
                   (usuario, contrasena_hashed))
    return cursor.fetchone()

def insertar_producto(cursor, id_, nombre, codigo, cantidad, estado):
    cursor.execute("""
        INSERT INTO PRODUCTOS (ID, NOMBRE, CODIGO_PRODUCTO, CANTIDAD, ESTADO)
        VALUES (:1, :2, :3, :4, :5)
    """, (id_, nombre, codigo, cantidad, estado))
    cursor.connection.commit()

def actualizar_producto(cursor, id_, nombre, cantidad, estado):
    cursor.execute("""
        UPDATE PRODUCTOS SET NOMBRE = :1, CANTIDAD = :2, ESTADO = :3 WHERE ID = :4
    """, (nombre, cantidad, estado, id_))
    cursor.connection.commit()

def eliminar_producto(cursor, id_):
    cursor.execute("DELETE FROM PRODUCTOS WHERE ID = :1", (id_,))
    cursor.connection.commit()

def listar_productos(cursor):
    cursor.execute("SELECT ID, NOMBRE, CODIGO_PRODUCTO, CANTIDAD, ESTADO FROM PRODUCTOS ORDER BY ID")
    return cursor.fetchall()

def insertar_historial(cursor, producto_id, usuario_id, accion, cantidad):
    cursor.execute("""
        INSERT INTO HISTORIAL (PRODUCTO_ID, USUARIO_ID, ACCION, CANTIDAD)
        VALUES (:1, :2, :3, :4)
    """, (producto_id, usuario_id, accion, cantidad))
    cursor.connection.commit()

def listar_historial(cursor):
    cursor.execute("""
        SELECT h.ID, p.NOMBRE, u.USUARIO, h.ACCION, h.CANTIDAD, h.FECHA
        FROM HISTORIAL h
        LEFT JOIN PRODUCTOS p ON h.PRODUCTO_ID = p.ID
        LEFT JOIN USUARIOS u ON h.USUARIO_ID = u.ID
        ORDER BY h.FECHA DESC
    """)
    return cursor.fetchall()


def registrar_movimiento(cursor, id_producto, tipo, cantidad, usuario_id):
    """Registra un movimiento de entrada o salida"""
    try:
        cursor.execute("SELECT ID, NOMBRE, CANTIDAD FROM PRODUCTOS WHERE ID = :1", (id_producto,))
        producto = cursor.fetchone()
        
        if not producto:
            return f"Error: Producto con ID {id_producto} no existe"
        
        
        cantidad_actual = producto[2]
        if tipo == 'ENTRADA':
            nueva_cantidad = cantidad_actual + cantidad
        else:  
            if cantidad_actual < cantidad:
                return f"Stock insuficiente. Stock actual: {cantidad_actual}, solicitado: {cantidad}"
            nueva_cantidad = cantidad_actual - cantidad
        
        
        estado = calcular_estado_db(nueva_cantidad)
        cursor.execute(
            "UPDATE PRODUCTOS SET CANTIDAD = :1, ESTADO = :2 WHERE ID = :3",
            (nueva_cantidad, estado, id_producto)
        )
        
        if tipo == 'ENTRADA':
            accion = 'ENTRADA'
        else:
            accion = 'SALIDA'
            
        insertar_historial(cursor, id_producto, usuario_id, accion, cantidad)
        
        cursor.connection.commit()
        return f"{tipo} de {cantidad} unidades del producto {producto[1]} registrada correctamente. Stock actual: {nueva_cantidad}"
        
    except Exception as e:
        return f"Error al registrar movimiento: {str(e)}"

def calcular_estado_db(cantidad):
    """Calcula el estado del producto basado en la cantidad"""
    try:
        c = int(cantidad)
    except:
        return 'DESCONOCIDO'
    if c == 0: 
        return 'Sin stock'
    if c < 10: 
        return 'Bajo stock'
    return 'Disponible'

def listar_movimientos(cursor):
    """Lista todos los movimientos del historial"""
    cursor.execute("""
        SELECT h.ID, p.NOMBRE, u.USUARIO, h.ACCION, h.CANTIDAD, h.FECHA
        FROM HISTORIAL h
        LEFT JOIN PRODUCTOS p ON h.PRODUCTO_ID = p.ID
        LEFT JOIN USUARIOS u ON h.USUARIO_ID = u.ID
        WHERE h.ACCION IN ('ENTRADA', 'SALIDA', 'CREAR', 'EDITAR', 'ELIMINAR')
        ORDER BY h.FECHA DESC
    """)
    return cursor.fetchall()

