import os
from flask import Flask, flash, redirect, render_template, request, url_for
import psycopg2
from psycopg2.extras import RealDictCursor
from productor import publicar_inscripcion

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-cursos")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "universidad_cursos"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "admin123"),
}


def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/contacto")
def contacto():
    return render_template("contacto.html")


@app.route("/cursos")
def cursos():
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, nombre, docente, horario, cupos_disponibles
                FROM cursos
                ORDER BY id ASC
                """
            )
            lista_cursos = cur.fetchall()
    return render_template("cursos.html", cursos=lista_cursos)


@app.route("/insertar_inscripcion", methods=["GET", "POST"])
def insertar_inscripcion():
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, nombre, horario, cupos_disponibles
                FROM cursos
                ORDER BY id ASC
                """
            )
            lista_cursos = cur.fetchall()

    if request.method == "POST":
        curso_id = request.form.get("curso_id", "").strip()
        codigo_estudiante = request.form.get("codigo_estudiante", "").strip()

        if not curso_id or not codigo_estudiante:
            flash("Debes seleccionar un curso e ingresar el código de estudiante.", "warning")
            return redirect(url_for("insertar_inscripcion"))

        try:
            solicitud_id = publicar_inscripcion(int(curso_id), codigo_estudiante)
            flash(
                f"Solicitud {solicitud_id} enviada a la cola 'solicitudes_inscripcion'.",
                "success",
            )
            return redirect(url_for("cursos"))
        except Exception as exc:
            flash(f"Error al enviar la inscripción: {exc}", "danger")

    return render_template("insertar_inscripcion.html", cursos=lista_cursos)


if __name__ == "__main__":
    app.run(debug=True)