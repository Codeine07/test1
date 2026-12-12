import os
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get("DATABASE_PATH", "estudiantes.db")


def get_connection():
    conexion = sqlite3.connect(app.config["DATABASE"])
    conexion.row_factory = sqlite3.Row
    return conexion


def init_db():
    with get_connection() as conexion:
        conexion.execute("""
        CREATE TABLE IF NOT EXISTS estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            carrera TEXT NOT NULL,
            nota REAL NOT NULL
        )
        """)
        conexion.commit()


def validar_estudiante(datos):
    if not isinstance(datos, dict):
        return "El cuerpo de la petición debe ser un JSON válido."

    nombre = datos.get("nombre")
    carrera = datos.get("carrera")
    nota = datos.get("nota")

    if not isinstance(nombre, str) or not nombre.strip():
        return "El campo 'nombre' es obligatorio y debe ser texto no vacío."
    if not isinstance(carrera, str) or not carrera.strip():
        return "El campo 'carrera' es obligatorio y debe ser texto no vacío."
    if isinstance(nota, bool) or not isinstance(nota, (int, float)):
        return "El campo 'nota' es obligatorio y debe ser numérico."
    if nota < 0 or nota > 20:
        return "El campo 'nota' debe estar entre 0 y 20."

    return None


@app.get("/estudiantes")
def listar_estudiantes():
    with get_connection() as conexion:
        filas = conexion.execute(
            "SELECT id, nombre, carrera, nota FROM estudiantes ORDER BY id"
        ).fetchall()
    estudiantes = [dict(fila) for fila in filas]
    return jsonify(estudiantes), 200


@app.get("/estudiantes/<int:estudiante_id>")
def consultar_estudiante(estudiante_id):
    with get_connection() as conexion:
        fila = conexion.execute(
            "SELECT id, nombre, carrera, nota FROM estudiantes WHERE id = ?",
            (estudiante_id,),
        ).fetchone()
    if fila is None:
        return jsonify({"error": "Estudiante no encontrado"}), 404
    return jsonify(dict(fila)), 200


@app.post("/estudiantes")
def registrar_estudiante():
    datos = request.get_json(silent=True)
    error = validar_estudiante(datos)
    if error:
        return jsonify({"error": error}), 400

    nombre = datos["nombre"].strip()
    carrera = datos["carrera"].strip()
    nota = float(datos["nota"])

    with get_connection() as conexion:
        cursor = conexion.execute(
            "INSERT INTO estudiantes (nombre, carrera, nota) VALUES (?, ?, ?)",
            (nombre, carrera, nota),
        )
        conexion.commit()
        nuevo_id = cursor.lastrowid

    return jsonify({
        "id": nuevo_id,
        "nombre": nombre,
        "carrera": carrera,
        "nota": nota,
    }), 201


@app.put("/estudiantes/<int:estudiante_id>")
def actualizar_estudiante(estudiante_id):
    datos = request.get_json(silent=True)
    error = validar_estudiante(datos)
    if error:
        return jsonify({"error": error}), 400

    nombre = datos["nombre"].strip()
    carrera = datos["carrera"].strip()
    nota = float(datos["nota"])

    with get_connection() as conexion:
        cursor = conexion.execute(
            """
            UPDATE estudiantes
            SET nombre = ?, carrera = ?, nota = ?
            WHERE id = ?
            """,
            (nombre, carrera, nota, estudiante_id),
        )
        conexion.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Estudiante no encontrado"}), 404

    return jsonify({
        "id": estudiante_id,
        "nombre": nombre,
        "carrera": carrera,
        "nota": nota,
    }), 200


@app.delete("/estudiantes/<int:estudiante_id>")
def eliminar_estudiante(estudiante_id):
    with get_connection() as conexion:
        cursor = conexion.execute(
            "DELETE FROM estudiantes WHERE id = ?",
            (estudiante_id,),
        )
        conexion.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Estudiante no encontrado"}), 404

    return jsonify({"mensaje": "Estudiante eliminado correctamente"}), 200


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
