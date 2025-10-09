import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import oracledb
import pandas as pd

# ---------------- CONEXIÓN ORACLE ----------------
def crear_conexion():
    try:
        return oracledb.connect(
            user="yuyito",
            password="1234",
            dsn="localhost/xepdb1"
        )
    except oracledb.Error as e:
        messagebox.showerror("Error de conexión", f"{e}")
        return None

usuario_actual_id = None

# ---------------- FUNCIONES AUXILIARES ----------------
def calcular_estado(cantidad):
    if cantidad == 0:
        return "SIN STOCK"
    elif cantidad < 10:
        return "STOCK BAJO"
    else:
        return "NORMAL"

def registrar_historial(cursor, producto_id, accion, cantidad):
    global usuario_actual_id
    cursor.execute("""
        INSERT INTO HISTORIAL (PRODUCTO_ID, USUARIO_ID, ACCION, CANTIDAD)
        VALUES (:1, :2, :3, :4)
    """, (producto_id, usuario_actual_id, accion, cantidad))
    cursor.connection.commit()

# ---------------- CRUD PRODUCTOS ----------------
def crear_producto(cursor, id, nombre, codigo, cantidad):
    try:
        estado = calcular_estado(cantidad)
        cursor.execute("""
            INSERT INTO PRODUCTOS (ID, NOMBRE, CODIGO_PRODUCTO, CANTIDAD, ESTADO)
            VALUES (:1, :2, :3, :4, :5)
        """, (id, nombre, codigo, cantidad, estado))
        cursor.connection.commit()
        registrar_historial(cursor, id, "CREAR", cantidad)
        messagebox.showinfo("Éxito", "Producto creado correctamente.")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")

def mostrar_productos(cursor):
    cursor.execute("SELECT * FROM PRODUCTOS ORDER BY ID")
    productos = cursor.fetchall()
    tree.delete(*tree.get_children())
    for prod in productos:
        tree.insert("", tk.END, values=prod)

def modificar_producto(cursor, id, nombre, cantidad):
    try:
        estado = calcular_estado(cantidad)
        cursor.execute("""
            UPDATE PRODUCTOS
            SET NOMBRE=:1, CANTIDAD=:2, ESTADO=:3
            WHERE ID=:4
        """, (nombre, cantidad, estado, id))
        cursor.connection.commit()
        registrar_historial(cursor, id, "EDITAR", cantidad)
        messagebox.showinfo("Éxito", "Producto actualizado.")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")

def eliminar_producto(cursor, id):
    confirm = messagebox.askyesno("Confirmar", "¿Eliminar este producto?")
    if confirm:
        cursor.execute("DELETE FROM PRODUCTOS WHERE ID=:1", (id,))
        cursor.connection.commit()
        registrar_historial(cursor, id, "ELIMINAR", 0)
        messagebox.showinfo("Éxito", "Producto eliminado.")

# ---------------- REPORTES ----------------
def exportar_reporte(cursor):
    try:
        cursor.execute("SELECT * FROM PRODUCTOS ORDER BY ID")
        productos = cursor.fetchall()
        cols = [d[0] for d in cursor.description]
        df = pd.DataFrame(productos, columns=cols)

        cursor.execute("""
            SELECT p.NOMBRE, u.USUARIO, h.ACCION, h.CANTIDAD, h.FECHA
            FROM HISTORIAL h
            LEFT JOIN PRODUCTOS p ON h.PRODUCTO_ID = p.ID
            LEFT JOIN USUARIOS u ON h.USUARIO_ID = u.ID
        """)
        historial = cursor.fetchall()
        cols_h = [d[0] for d in cursor.description]
        df_h = pd.DataFrame(historial, columns=cols_h)

        ruta = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                            filetypes=[("Excel files", "*.xlsx")])
        if ruta:
            with pd.ExcelWriter(ruta) as writer:
                df.to_excel(writer, sheet_name="Productos", index=False)
                df_h.to_excel(writer, sheet_name="Historial", index=False)
            messagebox.showinfo("Éxito", f"Reporte guardado en {ruta}")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")

# ---------------- USUARIOS ----------------
def registrar_usuario(cursor, usuario, correo, contrasena):
    try:
        cursor.execute("""
            INSERT INTO USUARIOS (USUARIO, CORREO, CONTRASENA, CONFIRMADO)
            VALUES (:1, :2, :3, 'S')
        """, (usuario, correo, contrasena))
        cursor.connection.commit()
        messagebox.showinfo("Éxito", "Usuario registrado correctamente.")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")

def verificar_usuario(cursor, usuario, contrasena):
    cursor.execute("""
        SELECT ID, CONFIRMADO FROM USUARIOS
        WHERE USUARIO=:1 AND CONTRASENA=:2
    """, (usuario, contrasena))
    row = cursor.fetchone()
    if not row:
        return None
    if row[1] == 'N':
        messagebox.showwarning("Cuenta no confirmada", "Confirma tu correo antes de iniciar sesión.")
        return None
    return row[0]

# ---------------- INTERFAZ PRINCIPAL ----------------
def interfaz():
    conexion = crear_conexion()
    cursor = conexion.cursor()

    ventana = tk.Tk()
    ventana.title("Control de Bodega")
    ventana.geometry("900x600")

    frame_inputs = ttk.LabelFrame(ventana, text="Datos del Producto", padding=15)
    frame_inputs.pack(fill="x", padx=15, pady=10)

    etiquetas = ["ID", "Nombre", "Código", "Cantidad"]
    entries = []
    for i, txt in enumerate(etiquetas):
        ttk.Label(frame_inputs, text=txt + ":").grid(row=i, column=0, padx=5, pady=5, sticky="e")
        e = ttk.Entry(frame_inputs, width=30)
        e.grid(row=i, column=1, padx=5, pady=5)
        entries.append(e)
    entry_id, entry_nombre, entry_codigo, entry_cantidad = entries

    frame_botones = tk.Frame(ventana)
    frame_botones.pack(pady=10)

    ttk.Button(frame_botones, text="Nuevo", command=lambda:[e.delete(0,tk.END) for e in entries]).grid(row=0, column=0, padx=5)
    ttk.Button(frame_botones, text="Guardar", command=lambda:[
        crear_producto(cursor, int(entry_id.get()), entry_nombre.get(), entry_codigo.get(), int(entry_cantidad.get())),
        mostrar_productos(cursor)]).grid(row=0, column=1, padx=5)
    ttk.Button(frame_botones, text="Editar", command=lambda:[
        modificar_producto(cursor, int(entry_id.get()), entry_nombre.get(), int(entry_cantidad.get())),
        mostrar_productos(cursor)]).grid(row=0, column=2, padx=5)
    ttk.Button(frame_botones, text="Eliminar", command=lambda:[
        eliminar_producto(cursor, int(entry_id.get())), mostrar_productos(cursor)]).grid(row=0, column=3, padx=5)
    ttk.Button(frame_botones, text="Reporte Excel", command=lambda:exportar_reporte(cursor)).grid(row=0, column=4, padx=5)

    frame_tree = ttk.Frame(ventana)
    frame_tree.pack(fill="both", expand=True, padx=15)

    global tree
    tree = ttk.Treeview(frame_tree, columns=("ID", "Nombre", "Código", "Cantidad", "Estado"), show="headings")
    for col in ("ID", "Nombre", "Código", "Cantidad", "Estado"):
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.pack(fill="both", expand=True)
    mostrar_productos(cursor)

    ventana.mainloop()
    conexion.close()

# ---------------- LOGIN ----------------
def login():
    conexion = crear_conexion()
    cursor = conexion.cursor()

    login_win = tk.Tk()
    login_win.title("Inicio de Sesión")
    login_win.geometry("350x300")

    ttk.Label(login_win, text="Usuario:").pack(pady=5)
    entry_user = ttk.Entry(login_win)
    entry_user.pack(pady=5)

    ttk.Label(login_win, text="Contraseña:").pack(pady=5)
    entry_pass = ttk.Entry(login_win, show="*")
    entry_pass.pack(pady=5)

    ttk.Label(login_win, text="Correo (solo para registro):").pack(pady=5)
    entry_mail = ttk.Entry(login_win)
    entry_mail.pack(pady=5)

    def ingresar():
        global usuario_actual_id
        usuario = entry_user.get()
        contrasena = entry_pass.get()
        uid = verificar_usuario(cursor, usuario, contrasena)
        if uid:
            usuario_actual_id = uid
            login_win.destroy()
            interfaz()
        else:
            messagebox.showerror("Error", "Usuario o contraseña inválidos.")

    def registrar():
        u = entry_user.get()
        c = entry_pass.get()
        m = entry_mail.get()
        if not all([u, c, m]):
            messagebox.showwarning("Campos vacíos", "Completa todos los campos.")
        else:
            registrar_usuario(cursor, u, m, c)

    ttk.Button(login_win, text="Iniciar Sesión", command=ingresar).pack(pady=10)
    ttk.Button(login_win, text="Registrarse", command=registrar).pack()

    login_win.mainloop()
    conexion.close()

# ---------------- EJECUCIÓN ----------------
if __name__ == "__main__":
    login()