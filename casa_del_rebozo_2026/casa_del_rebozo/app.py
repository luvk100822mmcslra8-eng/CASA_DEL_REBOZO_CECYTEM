from flask import Flask, jsonify, request, send_from_directory
import sqlite3, os

app = Flask(__name__, static_folder='.', static_url_path='')
BASE = os.path.dirname(os.path.abspath(__file__))

# --- USUARIO Y CONTRASEÑA DE ADMINISTRADOR ---
ADMIN_USER = "vale"
ADMIN_PASS = "123456"

def conectar():
    con = sqlite3.connect(os.path.join(BASE, 'casa.db'))
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = conectar()
    con.execute('CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, nombre TEXT, correo TEXT, telefono TEXT, pass TEXT)')
    con.execute('CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY, nombre TEXT, cat TEXT, precio REAL, stock INTEGER, img TEXT, desc TEXT)')
    if con.execute('SELECT COUNT(*) FROM productos').fetchone()[0] == 0:
        datos = [
            ("Rebozo tradicional rojo","Rebozos",520,8,"img/rebozo1.jpg","Hecho en telar"),
            ("Rebozo bordado multicolor","Rebozos",580,6,"img/rebozo2.jpg","Bordado mazahua"),
            ("Rebozo artesanal","Rebozos",550,5,"img/rebozo3.jpg","Hecho a mano"),
            ("Blusa bordada flores","Blusas",450,10,"img/blusa1.jpg","Bordado a mano"),
            ("Blusa tradicional mazahua","Blusas",480,8,"img/blusa2.jpg","Bordado a mano"),
            ("Blusa bordada colores","Blusas",460,7,"img/blusa3.jpg","Bordado a mano"),
            ("Vestido bordado con flores","Vestidos",890,4,"img/vestido1.jpg","Talla M"),
            ("Vestido tradicional","Vestidos",920,3,"img/vestido2.jpg","Talla M"),
            ("Vestido bordado artesanal","Vestidos",870,5,"img/vestido3.jpg","Talla S"),
            ("Accesorio bordado 1","Accesorios",180,12,"img/accesorio1.jpg","Hecho a mano"),
            ("Accesorio bordado 2","Accesorios",200,10,"img/accesorio2.jpg","Hecho a mano"),
            ("Accesorio bordado 3","Accesorios",190,9,"img/accesorio3.jpg","Hecho a mano"),
            ("Pieza de hogar 1","Hogar",420,5,"img/hogar1.jpg","Tejido a mano"),
            ("Pieza de hogar 2","Hogar",380,6,"img/hogar2.jpg","Tejido a mano"),
            ("Pieza de hogar 3","Hogar",400,4,"img/hogar3.jpg","Tejido a mano"),
        ]
        con.executemany('INSERT INTO productos (nombre,cat,precio,stock,img,desc) VALUES (?,?,?,?,?,?)', datos)
    con.commit(); con.close()

init_db()

@app.route('/')
def inicio(): return send_from_directory(BASE, 'index.html')
@app.route('/<path:archivo>')
def archivos(archivo): return send_from_directory(BASE, archivo)

@app.route('/api/datos')
def datos():
    con = conectar()
    productos = [dict(r) for r in con.execute('SELECT * FROM productos')]
    clientes = [dict(r) for r in con.execute('SELECT id, nombre, correo, telefono FROM clientes')]
    con.close()
    return jsonify({'productos': productos, 'clientes': clientes})

@app.route('/api/clientes', methods=['POST'])
def add_cliente():
    d = request.json
    con = conectar()
    con.execute('INSERT INTO clientes (nombre,correo,telefono,pass) VALUES (?,?,?,?)', (d['nombre'], d['correo'], d['telefono'], d.get('pass','')))
    con.commit(); con.close()
    return jsonify({'ok': True})

@app.route('/api/login', methods=['POST'])
def login():
    d = request.json
    con = conectar()
    c = con.execute('SELECT * FROM clientes WHERE correo=? AND pass=?', (d['correo'], d['pass'])).fetchone()
    con.close()
    if c: return jsonify({'ok': True, 'nombre': c['nombre']})
    return jsonify({'ok': False}), 401

@app.route('/api/restablecer', methods=['POST'])
def restablecer():
    d = request.json
    con = conectar()
    c = con.execute('SELECT * FROM clientes WHERE correo=?', (d['correo'],)).fetchone()
    if not c:
        con.close(); return jsonify({'ok': False}), 404
    con.execute('UPDATE clientes SET pass=? WHERE correo=?', (d['pass'], d['correo']))
    con.commit(); con.close()
    return jsonify({'ok': True})

@app.route('/api/admin-login', methods=['POST'])
def admin_login():
    d = request.json
    if d.get('usuario') == ADMIN_USER and d.get('pass') == ADMIN_PASS:
        return jsonify({'ok': True})
    return jsonify({'ok': False}), 401

@app.route('/api/productos', methods=['POST'])
def add_producto():
    d = request.json
    con = conectar()
    con.execute('INSERT INTO productos (nombre,cat,precio,stock,img,desc) VALUES (?,?,?,?,?,?)', (d['nombre'], d['cat'], d['precio'], d.get('stock',0), d['img'], d.get('desc','')))
    con.commit(); con.close()
    return jsonify({'ok': True})

@app.route('/api/productos/<int:pid>', methods=['DELETE'])
def del_producto(pid):
    con = conectar(); con.execute('DELETE FROM productos WHERE id=?', (pid,)); con.commit(); con.close()
    return jsonify({'ok': True})

@app.route('/api/clientes/<int:cid>', methods=['DELETE'])
def del_cliente(cid):
    con = conectar(); con.execute('DELETE FROM clientes WHERE id=?', (cid,)); con.commit(); con.close()
    return jsonify({'ok': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)