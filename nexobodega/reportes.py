import csv, zipfile, tempfile, os
from datetime import datetime

def export_csv_zip(productos, historial, ruta_zip):
    if not ruta_zip:
        return
    with tempfile.TemporaryDirectory() as td:
        prod_file = os.path.join(td, 'productos.csv')
        hist_file = os.path.join(td, 'historial.csv')
        with open(prod_file, 'w', newline='', encoding='utf-8') as pf:
            w = csv.writer(pf); w.writerow(['ID','Nombre','Codigo','Cantidad','Estado'])
            for p in productos: w.writerow([p[0], p[1], p[2], p[3], p[4]])
        with open(hist_file, 'w', newline='', encoding='utf-8') as hf:
            w = csv.writer(hf); w.writerow(['ID','Producto','Usuario','Accion','Cantidad','Fecha'])
            for h in historial:
                row = list(h)
                if isinstance(row[-1], datetime): row[-1] = row[-1].strftime('%Y-%m-%d %H:%M:%S')
                w.writerow(row)
        with zipfile.ZipFile(ruta_zip, 'w', zipfile.ZIP_DEFLATED) as z:
            z.write(prod_file, arcname='productos.csv'); z.write(hist_file, arcname='historial.csv')