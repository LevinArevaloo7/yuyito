import tkinter as tk
from tkinter import ttk, messagebox
import oracledb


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


#FUNCIONES

#crear el producto
def crear_producto(cursor, id, nombre, codigo, cantidad):
    try:
        cursor.execute("""
            INSERT INTO PRODUCTOS (ID, NOMBRE, CODIGO_PRODUCTO, CANTIDAD)
            VALUES (:1, :2, :3, :4)
        """, (id, nombre, codigo, cantidad))
        cursor.connection.commit()
        messagebox.showinfo("Éxito", "Producto creado.")
    except oracledb.IntegrityError:
        messagebox.showerror("Error", "ID o Código duplicado.")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")

#Esto muestra todos los productos
def mostrar_productos(cursor):
    try:
        cursor.execute("SELECT * FROM PRODUCTOS ORDER BY ID")
        productos = cursor.fetchall()
        tree.delete(*tree.get_children())
        for prod in productos:
            tree.insert("", tk.END, values=prod)
    except Exception as e:
        messagebox.showerror("Error", f"{e}")  

#aqui se actualiza los productos segun el id y se pueden modificar nombre y la cantidad
def modificar_producto(cursor, id, nombre, cantidad):
    try:
        cursor.execute("""
            UPDATE PRODUCTOS
            SET NOMBRE = :1, CANTIDAD = :2
            WHERE ID = :3
        """, (nombre, cantidad, id))
        cursor.connection.commit()
        if cursor.rowcount:
            messagebox.showinfo("Éxito", "Producto actualizado.")
        else:
            messagebox.showwarning("Aviso", "ID no encontrado.")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")


#solo elimina un producto segun su id
def eliminar_producto(cursor, id):
    try:
        confirm = messagebox.askyesno("Confirmar", "¿Eliminar este producto?")
        if confirm:
            cursor.execute("DELETE FROM PRODUCTOS WHERE ID = :1", (id,))
            cursor.connection.commit()
            if cursor.rowcount:
                messagebox.showinfo("Éxito", "Producto eliminado.")
            else:
                messagebox.showwarning("Aviso", "ID no encontrado.")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")


def registrar_usuario(cursor, usuario, contrasena):
    try:
        cursor.execute("""
            INSERT INTO USUARIOS (USUARIO, CONTRASENA)
            VALUES (:1, :2)
        """, (usuario, contrasena))
        cursor.connection.commit()
        messagebox.showinfo("Éxito", "Usuario registrado.")
    except oracledb.IntegrityError:
        messagebox.showerror("Error", "El nombre de usuario ya existe.")
    except Exception as e:
        messagebox.showerror("Error", f"{e}")

def verificar_usuario(cursor, usuario, contrasena):
    try:
        cursor.execute("""
            SELECT * FROM USUARIOS
            WHERE USUARIO = :1 AND CONTRASENA = :2
        """, (usuario, contrasena))
        return cursor.fetchone() is not None
    except Exception as e:
        messagebox.showerror("Error", f"{e}")
        return False

def interfaz():
    conexion = crear_conexion()
    if not conexion:
        return
    cursor = conexion.cursor()

    ventana = tk.Tk()
    ventana.title("Control de Bodega")
    ventana.geometry("800x600")
    ventana.resizable(False, False)

    estilo = ttk.Style(ventana)
    estilo.theme_use('clam')  
    estilo.configure("Treeview.Heading", font=('Segoe UI', 10, 'bold'))
    estilo.configure("Treeview", font=('Segoe UI', 10), rowheight=25)

    frame_inputs = ttk.LabelFrame(ventana, text="Datos del Producto", padding=(20, 10))
    frame_inputs.pack(fill="x", padx=20, pady=10)

    labels = ["ID:", "Nombre:", "Código:", "Cantidad:"]
    entries = []

    for idx, text in enumerate(labels):
        ttk.Label(frame_inputs, text=text).grid(row=idx, column=0, sticky="e", pady=5, padx=5)
        entry = ttk.Entry(frame_inputs, width=30)
        entry.grid(row=idx, column=1, sticky="w", pady=5, padx=5)
        entries.append(entry)

    entry_id, entry_nombre, entry_codigo, entry_cantidad = entries


    frame_botones = tk.Frame(ventana)
    frame_botones.pack(pady=10)

    def limpiar():
        for e in entries:
            e.delete(0, tk.END)
   
    def guardar():
        if not all(e.get() for e in entries):
            messagebox.showwarning("Campos vacíos", "Todos los campos son obligatorios.")
            return
        try:
            crear_producto(cursor,
                           int(entry_id.get()),
                           entry_nombre.get(),
                           entry_codigo.get(),
                           int(entry_cantidad.get()))
            mostrar_productos(cursor)
            limpiar()
        except Exception as e:
            messagebox.showerror("Error", f"Verifica los datos.\n{e}")

    ttk.Button(frame_botones, text="Nuevo", width=15, command=limpiar).grid(row=0, column=0, padx=10)
    ttk.Button(frame_botones, text="Guardar", width=15, command=guardar).grid(row=0, column=1, padx=10)
    ttk.Button(frame_botones, text="Cancelar", width=15, command=ventana.quit).grid(row=0, column=2, padx=10)

    ttk.Separator(ventana, orient='horizontal').pack(fill='x', padx=20, pady=10)

    frame_tree = tk.Frame(ventana)
    frame_tree.pack(fill="both", expand=True, padx=20)

    global tree
    tree = ttk.Treeview(frame_tree, columns=("ID", "Nombre", "Código", "Cantidad"), show="headings")
    for col in ("ID", "Nombre", "Código", "Cantidad"):
        tree.heading(col, text=col)
       

    tree.pack(fill="both")

    def seleccionar_fila(event):
        selected = tree.focus()
        if selected:
            valores = tree.item(selected, 'values')
            entry_id.delete(0, tk.END)
            entry_id.insert(0, valores[0])
            entry_nombre.delete(0, tk.END)
            entry_nombre.insert(0, valores[1])
            entry_codigo.delete(0, tk.END)
            entry_codigo.insert(0, valores[2])
            entry_cantidad.delete(0, tk.END)
            entry_cantidad.insert(0, valores[3])

    tree.bind("<<TreeviewSelect>>", seleccionar_fila)

    frame_abajo = tk.Frame(ventana)
    frame_abajo.pack(pady=10)

    def editar():
        try:
            modificar_producto(cursor,
                               int(entry_id.get()),
                               entry_nombre.get(),
                               int(entry_cantidad.get()))
            mostrar_productos(cursor)
            limpiar()
        except Exception as e:
            messagebox.showerror("Error", f"Datos invalidos.\n{e}")

    def eliminar():
        try:
            eliminar_producto(cursor, int(entry_id.get()))
            mostrar_productos(cursor)
            limpiar()
        except Exception as e:
            messagebox.showerror("Error", f"ID invalido.\n{e}")

    ttk.Button(frame_abajo, text="Editar", width=20, command=editar).grid(row=0, column=0, padx=20)
    ttk.Button(frame_abajo, text="Eliminar", width=20, command=eliminar).grid(row=0, column=1, padx=20)

    ventana.protocol("WM_DELETE_WINDOW", lambda: (cursor.close(), conexion.close(), ventana.destroy()))

    mostrar_productos(cursor)
    ventana.mainloop()

def login():
    conexion = crear_conexion()
    if not conexion:
        return
    cursor = conexion.cursor()

    login_win = tk.Tk()
    login_win.title("Inicio de Sesión")
    login_win.geometry("350x250")
    login_win.resizable(False, False)

    ttk.Label(login_win, text="Usuario:").pack(pady=10)
    entry_user = ttk.Entry(login_win, width=30)
    entry_user.pack()

    ttk.Label(login_win, text="Contraseña:").pack(pady=10)
    entry_pass = ttk.Entry(login_win, width=30, show="*")
    entry_pass.pack()

    def ingresar():
        usuario = entry_user.get()
        contrasena = entry_pass.get()
        if verificar_usuario(cursor, usuario, contrasena):
            login_win.destroy()
            interfaz()
        else:
            messagebox.showerror("Error", "Credenciales inválidas.")

    def registrar():
        usuario = entry_user.get()
        contrasena = entry_pass.get()
        if usuario and contrasena:
            registrar_usuario(cursor, usuario, contrasena)
        else:
            messagebox.showwarning("Campos vacíos", "Ingresa usuario y contraseña.")

    ttk.Button(login_win, text="Iniciar Sesión", command=ingresar).pack(pady=10)
    ttk.Button(login_win, text="Registrarse", command=registrar).pack()

    login_win.mainloop()
    cursor.close()
    conexion.close()

if __name__ == "__main__":
    login()
