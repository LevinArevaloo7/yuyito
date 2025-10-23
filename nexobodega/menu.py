import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from db import listar_productos, insertar_producto, actualizar_producto, eliminar_producto, insertar_historial, listar_historial
from utils import sha256, generar_codigo_verificacion, enviar_email_smtp
from reportes import export_csv_zip
import csv, zipfile, tempfile, os
from datetime import datetime

def calcular_estado(cantidad):
    try:
        c = int(cantidad)
    except:
        return 'DESCONOCIDO'
    if c == 0: return 'Sin stock'
    if c < 10: return 'Bajo stock'
    return 'Disponible'

def abrir_ui_principal(conn, app_state):
    cursor = conn.cursor()
    rol = app_state.get('rol', 'usuario')
    usuario = app_state.get('usuario')
    ventana = tk.Toplevel()
    ventana.title(f'NexoBodega - {usuario} ({rol})')
    ventana.geometry('1000x650')

    frame_inputs = ttk.LabelFrame(ventana, text='Datos del Producto'); frame_inputs.pack(fill='x', padx=12, pady=8)
    labels = ['ID','Nombre','Código','Cantidad']; entries = {}
    for i,lbl in enumerate(labels):
        ttk.Label(frame_inputs, text=lbl+':').grid(row=i, column=0, padx=6, pady=6, sticky='e')
        e = ttk.Entry(frame_inputs, width=30); e.grid(row=i, column=1, padx=6, pady=6); entries[lbl.lower()] = e

    frame_btn = tk.Frame(ventana); frame_btn.pack(pady=6)
    def limpiar(): 
        for e in entries.values(): e.delete(0, tk.END)

    def guardar():
        try:
            id_ = int(entries['id'].get()); nombre = entries['nombre'].get(); codigo = entries['código'].get(); cantidad = int(entries['cantidad'].get())
        except:
            messagebox.showwarning('Datos inválidos','ID y Cantidad numéricos'); return
        try:
            insertar_producto(cursor, id_, nombre, codigo, cantidad, calcular_estado(cantidad))
            insertar_historial(cursor, id_, app_state.get('usuario_id'), 'CREAR', cantidad)
            refresh_tree()
            limpiar()
        except Exception as e:
            messagebox.showerror('Error guardar', str(e))

    def editar():
        try:
            id_ = int(entries['id'].get()); nombre = entries['nombre'].get(); cantidad = int(entries['cantidad'].get())
        except:
            messagebox.showwarning('Datos inválidos','Verifica'); return
        try:
            actualizar_producto(cursor, id_, nombre, cantidad, calcular_estado(cantidad))
            insertar_historial(cursor, id_, app_state.get('usuario_id'), 'EDITAR', cantidad)
            refresh_tree()
            limpiar()
        except Exception as e:
            messagebox.showerror('Error editar', str(e))

    def borrar():
        try:
            id_ = int(entries['id'].get())
        except:
            messagebox.showwarning('ID inválido','ID numérico'); return
        if messagebox.askyesno('Confirmar','Eliminar producto?'):
            try:
                eliminar_producto(cursor, id_)
                insertar_historial(cursor, id_, app_state.get('usuario_id'), 'ELIMINAR', 0)
                refresh_tree(); limpiar()
            except Exception as e:
                messagebox.showerror('Error eliminar', str(e))

    if rol == 'admin':
        ttk.Button(frame_btn, text='Nuevo', width=14, command=limpiar).grid(row=0, column=0, padx=6)
        ttk.Button(frame_btn, text='Guardar', width=14, command=guardar).grid(row=0, column=1, padx=6)
        ttk.Button(frame_btn, text='Editar', width=14, command=editar).grid(row=0, column=2, padx=6)
        ttk.Button(frame_btn, text='Eliminar', width=14, command=borrar).grid(row=0, column=3, padx=6)
    else:
        ttk.Label(frame_btn, text='Modo: Usuario (solo consulta)').grid(row=0, column=0)

    ttk.Button(frame_btn, text='Ver Historial', width=14, command=lambda: ventana_historial(cursor, ventana)).grid(row=0, column=4, padx=6)
    ttk.Button(frame_btn, text='Exportar Reporte (ZIP CSV)', width=20, command=lambda: export_csv_zip(listar_productos(cursor), listar_historial(cursor), filedialog.asksaveasfilename(defaultextension='.zip'))).grid(row=0, column=5, padx=6)

    frame_tree = ttk.Frame(ventana); frame_tree.pack(fill='both', expand=True, padx=12, pady=8)
    cols = ('ID','Nombre','Codigo','Cantidad','Estado'); tree = ttk.Treeview(frame_tree, columns=cols, show='headings')
    for c in cols: tree.heading(c, text=c); tree.column(c, width=150, anchor='center')
    tree.pack(fill='both', expand=True, side='left')
    sb = ttk.Scrollbar(frame_tree, orient='vertical', command=tree.yview); tree.configure(yscroll=sb.set); sb.pack(side='right', fill='y')

    def on_select(event):
        sel = tree.focus(); 
        if sel:
            vals = tree.item(sel, 'values')
            entries['id'].delete(0, tk.END); entries['id'].insert(0, vals[0])
            entries['nombre'].delete(0, tk.END); entries['nombre'].insert(0, vals[1])
            entries['código'].delete(0, tk.END); entries['código'].insert(0, vals[2])
            entries['cantidad'].delete(0, tk.END); entries['cantidad'].insert(0, vals[3])
    tree.bind('<<TreeviewSelect>>', on_select)

    def refresh_tree():
        for i in tree.get_children(): tree.delete(i)
        for p in listar_productos(cursor): tree.insert('', tk.END, values=p)
    refresh_tree()
    ventana.mainloop()

def ventana_historial(cursor, parent):
    top = tk.Toplevel(parent); top.title('Historial de Movimientos'); top.geometry('900x450')
    cols = ('ID','Producto','Usuario','Accion','Cantidad','Fecha'); tree_h = ttk.Treeview(top, columns=cols, show='headings')
    for c in cols: tree_h.heading(c, text=c); tree_h.column(c, width=140, anchor='center')
    tree_h.pack(fill='both', expand=True, side='left'); sb = ttk.Scrollbar(top, orient='vertical', command=tree_h.yview)
    tree_h.configure(yscroll=sb.set); sb.pack(side='right', fill='y')
    for r in listar_historial(cursor):
        row = list(r)
        if hasattr(row[-1], 'strftime'):
            row[-1] = row[-1].strftime('%Y-%m-%d %H:%M:%S')
        tree_h.insert('', tk.END, values=row)
    
    def export_hist_csv():
        ruta = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files','*.csv')], parent=top, title='Guardar historial como CSV')
        if not ruta: return
        import csv
        try:
            with open(ruta, 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f); w.writerow(cols)
                for r in listar_historial(cursor):
                    row = list(r)
                    if hasattr(row[-1], 'strftime'): row[-1] = row[-1].strftime('%Y-%m-%d %H:%M:%S')
                    w.writerow(row)
            messagebox.showinfo('Exportado', f'Historial exportado a: {ruta}')
        except Exception as e:
            messagebox.showerror('Error', f'No se pudo exportar historial:\n{e}')
