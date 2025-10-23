import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from db import crear_conexion, crear_admin_por_defecto, crear_usuario, confirmar_usuario, obtener_usuario_por_credenciales
from email_utils import sha256, generar_codigo_verificacion, enviar_email_smtp  # ¡Cambiado a email_utils!
from menu import abrir_ui_principal

SMTP_CONF = {
    'enabled': False,
    'host': 'smtp.gmail.com',
    'port': 587,
    'user': '',
    'password': '',
    'from_addr': ''
}

APP_STATE = {'usuario_id': None, 'usuario': None, 'rol': None}

def ventana_login():
    conn = crear_conexion()
    if conn is None:
        return
    crear_admin_por_defecto(conn, usuario='admin', correo='admin@ejemplo.com', contrasena_hashed=sha256('1234'))
    cursor = conn.cursor()

    root = tk.Tk()
    root.title('NexoBodega - Login')
    root.geometry('420x420')

    ttk.Label(root, text='Usuario:').pack(pady=6)
    entry_user = ttk.Entry(root)
    entry_user.pack(pady=2)
    
    ttk.Label(root, text='Contraseña:').pack(pady=6)
    entry_pass = ttk.Entry(root, show='*')
    entry_pass.pack(pady=2)

    def ingresar():
        u = entry_user.get().strip()
        p = entry_pass.get().strip()
        if not (u and p):
            messagebox.showwarning('Datos vacíos', 'Ingresa usuario y contraseña.')
            return
        hashed = sha256(p)
        row = obtener_usuario_por_credenciales(cursor, u, hashed)
        if not row:
            messagebox.showerror('Error', 'Usuario o contraseña inválidos.')
            return
        if int(row[3]) == 0:
            messagebox.showwarning('Cuenta no confirmada', 'Confirma tu correo antes de iniciar sesión.')
            return
        APP_STATE['usuario_id'] = int(row[0])
        APP_STATE['usuario'] = row[1]
        APP_STATE['rol'] = row[2]
        root.withdraw()
        abrir_ui_principal(conn, APP_STATE)
    
    def abrir_registro():
        reg = tk.Toplevel(root)
        reg.title('Registrar usuario')
        reg.geometry('420x450')
        
        ttk.Label(reg, text='Usuario:').pack(pady=4)
        in_user = ttk.Entry(reg)
        in_user.pack(pady=2)
        
        ttk.Label(reg, text='Contraseña:').pack(pady=4)
        in_pass = ttk.Entry(reg, show='*')
        in_pass.pack(pady=2)
        
        ttk.Label(reg, text='Confirmar contraseña:').pack(pady=4)
        in_pass2 = ttk.Entry(reg, show='*')
        in_pass2.pack(pady=2)
        
        ttk.Label(reg, text='Correo electrónico:').pack(pady=4)
        in_mail = ttk.Entry(reg)
        in_mail.pack(pady=2)

        def hacer_registro():
            usuario = in_user.get().strip()
            pwd = in_pass.get().strip()
            pwd2 = in_pass2.get().strip()
            correo = in_mail.get().strip()
            
            if not (usuario and pwd and pwd2 and correo):
                messagebox.showwarning('Datos incompletos','Completa todos los campos.')
                return
            if pwd != pwd2:
                messagebox.showwarning('Contraseñas','Las contraseñas no coinciden.')
                return
            try:
                hashed = sha256(pwd)
                crear_usuario(cursor, usuario, correo, hashed)
            except Exception as e:
                messagebox.showerror('Error registro', str(e))
                return
            
            code = generar_codigo_verificacion()
            sent = enviar_email_smtp(SMTP_CONF, correo, 'NexoBodega - Código de verificación', f'Tu codigo: {code}')
            if sent:
                messagebox.showinfo('Código enviado', 'Revisa tu correo para el código de verificación.')
            else:
                messagebox.showinfo('Código (local)', f'Tu código es: {code}')
            
            val = simpledialog.askstring('Confirmación', 'Ingresa el código recibido:')
            if val and val.strip().upper() == code:
                try:
                    confirmar_usuario(cursor, usuario)
                    messagebox.showinfo('Confirmado', 'Cuenta confirmada. Ya puedes iniciar sesión.')
                except Exception as e:
                    messagebox.showerror('Error', str(e))
            else:
                messagebox.showwarning('Código inválido', 'Código incorrecto o cancelado.')
            reg.destroy()

        ttk.Button(reg, text='Registrar y confirmar', command=hacer_registro).pack(pady=8)

    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=12)
    ttk.Button(btn_frame, text='Iniciar sesión', command=ingresar).grid(row=0, column=0, padx=8)
    ttk.Button(btn_frame, text='Registrarse', command=abrir_registro).grid(row=0, column=1, padx=8)

    root.mainloop()
    cursor.close()
    conn.close()