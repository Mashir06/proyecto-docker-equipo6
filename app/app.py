import os
import pymysql
from flask import Flask, render_template, request, redirect, url_for, abort

app = Flask(__name__)

ESTADOS = ("pendiente", "confirmada", "cancelada")


def conectar():
    # Las credenciales llegan como variables de entorno desde .env (via compose.yaml).
    # DB_HOST=db es el nombre del servicio: lo resuelve el DNS interno de Docker.
    return pymysql.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        cursorclass=pymysql.cursors.DictCursor,
    )


@app.route("/")
def listar():
    estado = request.args.get("estado")
    if estado not in ESTADOS:
        estado = None
    with conectar() as con, con.cursor() as cur:
        if estado:
            cur.execute("SELECT * FROM citas WHERE estado = %s ORDER BY fecha, hora", (estado,))
        else:
            cur.execute("SELECT * FROM citas ORDER BY fecha, hora")
        citas = cur.fetchall()
    return render_template("index.html", citas=citas, estados=ESTADOS, filtro=estado)


@app.route("/citas", methods=["POST"])
def crear():
    f = request.form
    with conectar() as con, con.cursor() as cur:
        # Consulta parametrizada (%s) para evitar inyección SQL.
        cur.execute(
            "INSERT INTO citas (solicitante, motivo, fecha, hora) VALUES (%s, %s, %s, %s)",
            (f["solicitante"], f["motivo"], f["fecha"], f["hora"]),
        )
        con.commit()
    return redirect(url_for("listar"))


def obtener(cur, id):
    cur.execute("SELECT * FROM citas WHERE id = %s", (id,))
    cita = cur.fetchone()
    if cita is None:
        abort(404)
    return cita


@app.route("/citas/<int:id>/editar", methods=["GET", "POST"])
def editar(id):
    with conectar() as con, con.cursor() as cur:
        cita = obtener(cur, id)
        if request.method == "POST":
            f = request.form
            if f["estado"] not in ESTADOS:
                abort(400)
            cur.execute(
                "UPDATE citas SET solicitante=%s, motivo=%s, fecha=%s, hora=%s, estado=%s WHERE id=%s",
                (f["solicitante"], f["motivo"], f["fecha"], f["hora"], f["estado"], id),
            )
            con.commit()
            return redirect(url_for("listar"))
    return render_template("editar.html", c=cita, estados=ESTADOS)


@app.route("/citas/<int:id>/eliminar", methods=["POST"])
def eliminar(id):
    with conectar() as con, con.cursor() as cur:
        cur.execute("DELETE FROM citas WHERE id = %s", (id,))
        con.commit()
    return redirect(url_for("listar"))


if __name__ == "__main__":
    # 0.0.0.0 para aceptar conexiones desde fuera del contenedor.
    app.run(host="0.0.0.0", port=5000)
