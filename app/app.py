import os
import pymysql
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)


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
    with conectar() as con, con.cursor() as cur:
        cur.execute("SELECT * FROM citas ORDER BY fecha, hora")
        citas = cur.fetchall()
    return render_template("index.html", citas=citas)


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


if __name__ == "__main__":
    # 0.0.0.0 para aceptar conexiones desde fuera del contenedor.
    app.run(host="0.0.0.0", port=5000)
