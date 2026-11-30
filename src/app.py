import math
import secrets

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto


def _positive_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return number


def create_app():
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)
    warehouses = []

    @app.get("/")
    def index():
        return render_template("index.html", warehouses=warehouses)

    @app.post("/warehouses")
    def create_warehouse():
        name = request.form.get("name", "").strip()
        capacity = _positive_number(request.form.get("capacity"))
        if not name:
            flash("Anna varastolle nimi.", "error")
        if capacity is None:
            flash("Tilavuuden tulee olla positiivinen luku.", "error")
        if name and capacity is not None:
            warehouses.append((name, Varasto(capacity)))
        return redirect(url_for("index"))

    @app.post("/warehouses/<int:warehouse_id>/add")
    def add_stock(warehouse_id):
        if warehouse_id >= len(warehouses):
            abort(404)
        amount = _positive_number(request.form.get("amount"))
        if amount is None:
            flash("Määrän tulee olla positiivinen luku.", "error")
        else:
            warehouses[warehouse_id][1].lisaa_varastoon(amount)
        return redirect(url_for("index"))

    @app.post("/warehouses/<int:warehouse_id>/take")
    def take_stock(warehouse_id):
        if warehouse_id >= len(warehouses):
            abort(404)
        amount = _positive_number(request.form.get("amount"))
        if amount is None:
            flash("Määrän tulee olla positiivinen luku.", "error")
        else:
            warehouses[warehouse_id][1].ota_varastosta(amount)
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run()
