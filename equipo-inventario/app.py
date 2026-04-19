"""
Sistema de Gestión de Inventario
Backend con Flask + MySQL (AWS RDS)
"""

import os
import time
import mysql.connector
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# ─────────────────────────────────────────────
# Configuración de conexión desde variables de entorno
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host":     os.environ.get("DB_HOST"),
    "user":     os.environ.get("DB_USER"),
    "password": os.environ.get("DB_PASSWORD"),
    "database": os.environ.get("DB_NAME", "inventario"),
    "port":     int(os.environ.get("DB_PORT", 3306)),
}

def get_connection():
    """Crea y retorna una conexión a la base de datos."""
    return mysql.connector.connect(**DB_CONFIG)


# ─────────────────────────────────────────────
# HTML mínimo para la interfaz en navegador
# ─────────────────────────────────────────────
HTML_INDEX = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Inventario</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; padding: 0 20px; }
    h1 { color: #2c3e50; }
    h2 { color: #34495e; margin-top: 30px; }
    form { background: #f4f6f7; padding: 16px; border-radius: 8px; margin-bottom: 20px; }
    input, select { margin: 6px 0; padding: 6px; width: 100%; box-sizing: border-box; }
    button { background: #2980b9; color: white; padding: 8px 20px; border: none; border-radius: 4px; cursor: pointer; }
    button:hover { background: #1a6fa0; }
    a { display: inline-block; margin: 6px 4px; color: #2980b9; }
    .note { font-size: 0.85em; color: #888; }
  </style>
</head>
<body>
  <h1>📦 Sistema de Gestión de Inventario</h1>

  <h2>Registrar Producto</h2>
  <form action="/productos" method="post" enctype="application/x-www-form-urlencoded"
        onsubmit="submitForm(event, this, '/productos')">
    <input name="nombre"      placeholder="Nombre del producto" required>
    <input name="categoria"   placeholder="Categoría" required>
    <input name="cantidad"    type="number" placeholder="Cantidad inicial" required>
    <input name="precio"      type="number" step="0.01" placeholder="Precio" required>
    <input name="stock_minimo" type="number" placeholder="Stock mínimo" required>
    <button type="submit">Registrar Producto</button>
  </form>

  <h2>Registrar Movimiento</h2>
  <form onsubmit="submitForm(event, this, '/movimientos')">
    <input name="producto_id" type="number" placeholder="ID del producto" required>
    <select name="tipo">
      <option value="entrada">Entrada</option>
      <option value="salida">Salida</option>
    </select>
    <input name="cantidad" type="number" placeholder="Cantidad" required>
    <input name="descripcion" placeholder="Descripción (opcional)">
    <button type="submit">Registrar Movimiento</button>
    <p class="note">⚠️ Las salidas ejecutan una tarea pesada (~5 seg)</p>
  </form>

  <h2>Consultas</h2>
  <a href="/productos">📋 Ver todos los productos (JSON)</a>
  <a href="/stock">📊 Ver stock actual (JSON)</a>
  <a href="/bajo-stock">⚠️ Productos con bajo stock (JSON)</a>

  <script>
    async function submitForm(e, form, url) {
      e.preventDefault();
      const data = new URLSearchParams(new FormData(form));
      const res  = await fetch(url, { method: 'POST', body: data });
      const json = await res.json();
      alert(JSON.stringify(json, null, 2));
    }
  </script>
</body>
</html>
"""


# ─────────────────────────────────────────────
# RUTA 1 – Interfaz HTML principal
# ─────────────────────────────────────────────
@app.route("/")
def index():
    """Devuelve la interfaz HTML accesible desde el navegador."""
    return render_template_string(HTML_INDEX)


# ─────────────────────────────────────────────
# RUTA 2 – GET /productos  →  lista todos los productos
# ─────────────────────────────────────────────
@app.route("/productos", methods=["GET"])
def listar_productos():
    """Consulta y devuelve todos los productos registrados en la BD."""
    conn   = None
    cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        # Consulta con parámetros seguros (sin concatenación)
        cursor.execute("SELECT * FROM productos ORDER BY id DESC")
        productos = cursor.fetchall()
        return jsonify({"ok": True, "productos": productos}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        # Siempre cerrar cursor y conexión
        if cursor: cursor.close()
        if conn:   conn.close()


# ─────────────────────────────────────────────
# RUTA 3 – POST /productos  →  registra un producto
# ─────────────────────────────────────────────
@app.route("/productos", methods=["POST"])
def crear_producto():
    """Registra un nuevo producto en la base de datos."""
    conn   = None
    cursor = None
    try:
        # Acepta JSON o form-data
        data         = request.form if request.form else request.get_json(force=True)
        nombre       = data["nombre"]
        categoria    = data["categoria"]
        cantidad     = int(data["cantidad"])
        precio       = float(data["precio"])
        stock_minimo = int(data["stock_minimo"])

        conn   = get_connection()
        cursor = conn.cursor()
        # Uso de %s para evitar SQL injection
        sql = """INSERT INTO productos (nombre, categoria, cantidad, precio, stock_minimo)
                 VALUES (%s, %s, %s, %s, %s)"""
        cursor.execute(sql, (nombre, categoria, cantidad, precio, stock_minimo))
        conn.commit()
        return jsonify({"ok": True, "id": cursor.lastrowid, "mensaje": "Producto registrado"}), 201
    except KeyError as e:
        return jsonify({"ok": False, "error": f"Campo requerido: {e}"}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        if cursor: cursor.close()
        if conn:   conn.close()


# ─────────────────────────────────────────────
# RUTA 4 – POST /movimientos  →  entrada o salida
# ─────────────────────────────────────────────
@app.route("/movimientos", methods=["POST"])
def registrar_movimiento():
    """
    Registra un movimiento de inventario (entrada o salida).
    Si es una SALIDA, ejecuta una tarea pesada simulada con time.sleep(5).
    """
    conn   = None
    cursor = None
    try:
        data        = request.form if request.form else request.get_json(force=True)
        producto_id = int(data["producto_id"])
        tipo        = data["tipo"]          # 'entrada' o 'salida'
        cantidad    = int(data["cantidad"])
        descripcion = data.get("descripcion", "")

        if tipo not in ("entrada", "salida"):
            return jsonify({"ok": False, "error": "tipo debe ser 'entrada' o 'salida'"}), 400

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Verificar que el producto existe
        cursor.execute("SELECT * FROM productos WHERE id = %s", (producto_id,))
        producto = cursor.fetchone()
        if not producto:
            return jsonify({"ok": False, "error": "Producto no encontrado"}), 404

        # Validar stock suficiente para salida
        if tipo == "salida":
            if producto["cantidad"] < cantidad:
                return jsonify({"ok": False, "error": "Stock insuficiente"}), 400
            # ── TAREA PESADA SIMULADA ──────────────────────────────────────
            # Simula procesamiento intensivo (ej: cálculo de lotes, reportes)
            time.sleep(5)
            # ──────────────────────────────────────────────────────────────
            nueva_cantidad = producto["cantidad"] - cantidad
        else:
            nueva_cantidad = producto["cantidad"] + cantidad

        # Registrar el movimiento
        sql_mov = """INSERT INTO movimientos (producto_id, tipo, cantidad, descripcion)
                     VALUES (%s, %s, %s, %s)"""
        cursor.execute(sql_mov, (producto_id, tipo, cantidad, descripcion))

        # Actualizar stock del producto
        cursor.execute("UPDATE productos SET cantidad = %s WHERE id = %s",
                       (nueva_cantidad, producto_id))

        # Verificar si queda bajo stock y generar alerta
        if nueva_cantidad <= producto["stock_minimo"]:
            sql_alerta = """INSERT INTO alertas (producto_id, mensaje)
                            VALUES (%s, %s)"""
            cursor.execute(sql_alerta,
                           (producto_id, f"Stock bajo: {nueva_cantidad} unidades"))

        conn.commit()
        return jsonify({
            "ok": True,
            "mensaje": f"Movimiento de {tipo} registrado",
            "stock_actual": nueva_cantidad
        }), 201
    except KeyError as e:
        return jsonify({"ok": False, "error": f"Campo requerido: {e}"}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        if cursor: cursor.close()
        if conn:   conn.close()


# ─────────────────────────────────────────────
# RUTA 5 – GET /stock  →  stock actual de todos los productos
# ─────────────────────────────────────────────
@app.route("/stock", methods=["GET"])
def consultar_stock():
    """Devuelve el stock actual de todos los productos."""
    conn   = None
    cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, nombre, categoria, cantidad, stock_minimo,
                   CASE WHEN cantidad <= stock_minimo THEN 'BAJO' ELSE 'OK' END AS estado
            FROM productos
            ORDER BY nombre
        """)
        stock = cursor.fetchall()
        return jsonify({"ok": True, "stock": stock}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        if cursor: cursor.close()
        if conn:   conn.close()


# ─────────────────────────────────────────────
# RUTA 6 – GET /bajo-stock  →  productos con stock bajo
# ─────────────────────────────────────────────
@app.route("/bajo-stock", methods=["GET"])
def bajo_stock():
    """Devuelve productos cuya cantidad actual es menor o igual al stock mínimo."""
    conn   = None
    cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        # Consulta parametrizada segura
        cursor.execute("""
            SELECT p.id, p.nombre, p.categoria, p.cantidad, p.stock_minimo,
                   a.mensaje AS ultima_alerta
            FROM productos p
            LEFT JOIN alertas a ON a.producto_id = p.id
            WHERE p.cantidad <= p.stock_minimo
            ORDER BY p.cantidad ASC
        """)
        productos = cursor.fetchall()
        return jsonify({"ok": True, "bajo_stock": productos, "total": len(productos)}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        if cursor: cursor.close()
        if conn:   conn.close()


# ─────────────────────────────────────────────
# Punto de entrada
# ─────────────────────────────────────────────
if __name__ == "__main__":
    # host=0.0.0.0 para que sea accesible desde fuera del contenedor
    app.run(host="0.0.0.0", port=5000, debug=False)
