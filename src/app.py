"""Flask web interface for the warehouse application."""

import math
import os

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

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev")
varastot = []


@app.get("/")
def index():
    """Show all warehouses and the warehouse creation form."""
    return render_template("index.html", varastot=varastot)


def lue_luku(kentta):
    """Read a non-negative number from a submitted form field."""
    try:
        maara = float(request.form.get(kentta, ""))
    except ValueError:
        flash("Syötteen tulee olla numero.", "error")
        return None

    if not math.isfinite(maara):
        flash("Syötteen tulee olla äärellinen numero.", "error")
        return None

    if maara < 0:
        flash("Arvo ei voi olla negatiivinen.", "error")
        return None
    return maara


def tarkista_varasto(varasto_id):
    """Abort with 404 when the requested warehouse does not exist."""
    if not 0 <= varasto_id < len(varastot):
        abort(404)


@app.post("/varastot")
def luo_varasto():
    """Create a warehouse and return to the front page."""
    nimi = request.form["nimi"]
    tilavuus = lue_luku("tilavuus")
    if tilavuus is None:
        return redirect(url_for("index"))
    if tilavuus <= 0:
        flash("Tilavuuden tulee olla positiivinen.", "error")
        return redirect(url_for("index"))

    varastot.append({"nimi": nimi, "varasto": Varasto(tilavuus)})
    return redirect(url_for("index"))


@app.post("/varastot/<int:varasto_id>/lisaa")
def lisaa_varastoon(varasto_id):
    """Add goods to the selected warehouse."""
    tarkista_varasto(varasto_id)
    maara = lue_luku("maara")
    if maara is None:
        return redirect(url_for("index"))

    varastot[varasto_id]["varasto"].lisaa_varastoon(maara)
    return redirect(url_for("index"))


@app.post("/varastot/<int:varasto_id>/ota")
def ota_varastosta(varasto_id):
    """Remove goods from the selected warehouse."""
    tarkista_varasto(varasto_id)
    maara = lue_luku("maara")
    if maara is None:
        return redirect(url_for("index"))

    varastot[varasto_id]["varasto"].ota_varastosta(maara)
    return redirect(url_for("index"))
