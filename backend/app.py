import os
import psycopg2
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()  # lee .env en desarrollo

app = Flask(__name__)
CORS(app)  # permitir llamadas desde frontend en otro puerto

def get_conn():
    return psycopg2.connect(
        host=os.environ.get("PGHOST"),
        port=os.environ.get("PGPORT", 5432),
        dbname=os.environ.get("PGDATABASE"),
        user=os.environ.get("PGUSER"),
        password=os.environ.get("PGPASSWORD"),
    )

def row_to_dict(row):
    return {"id": row[0], "nombre": row[1], "apellido": row[2], "edad": row[3]}

@app.get("/alumnos")
def listar_alumnos():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, nombre, apellido, edad FROM alumno ORDER BY id;")
        rows = cur.fetchall()
    return jsonify([row_to_dict(r) for r in rows])

@app.get("/alumnos/<int:id>")
def obtener_alumno(id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, nombre, apellido, edad FROM alumno WHERE id=%s;", (id,))
        row = cur.fetchone()
    if not row:
        return jsonify({"error": "Alumno no encontrado"}), 404
    return jsonify(row_to_dict(row))

@app.get("/alumnos/search")
def buscar_alumnos():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    like = f"%{q}%"
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT id, nombre, apellido, edad
               FROM alumno
               WHERE nombre ILIKE %s OR apellido ILIKE %s
               ORDER BY id;""",
            (like, like),
        )
        rows = cur.fetchall()
    return jsonify([row_to_dict(r) for r in rows])

@app.post("/alumnos")
def agregar_alumno():
    data = request.get_json(silent=True) or {}
    nombre = data.get("nombre", "").strip()
    apellido = data.get("apellido", "").strip()
    edad = data.get("edad")
    if not nombre or not apellido or not isinstance(edad, int):
        return jsonify({"error": "Datos inválidos"}), 400
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO alumno (nombre, apellido, edad) VALUES (%s, %s, %s) RETURNING id;",
            (nombre, apellido, edad),
        )
        new_id = cur.fetchone()[0]
        conn.commit()
    return jsonify({"mensaje": "Alumno agregado", "id": new_id}), 201

@app.put("/alumnos/<int:id>")
def modificar_alumno(id):
    data = request.get_json(silent=True) or {}
    nombre = data.get("nombre", "").strip()
    apellido = data.get("apellido", "").strip()
    edad = data.get("edad")
    if not nombre or not apellido or not isinstance(edad, int):
        return jsonify({"error": "Datos inválidos"}), 400
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE alumno SET nombre=%s, apellido=%s, edad=%s WHERE id=%s RETURNING id;",
            (nombre, apellido, edad, id),
        )
        updated = cur.fetchone()
        conn.commit()
    if not updated:
        return jsonify({"error": "Alumno no encontrado"}), 404
    return jsonify({"mensaje": "Alumno actualizado"})

@app.delete("/alumnos/<int:id>")
def eliminar_alumno(id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM alumno WHERE id=%s RETURNING id;", (id,))
        deleted = cur.fetchone()
        conn.commit()
    if not deleted:
        return jsonify({"error": "Alumno no encontrado"}), 404
    return jsonify({"mensaje": "Alumno eliminado"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
