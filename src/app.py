"""Flask web interface for the warehouse application."""

from flask import Flask, redirect, render_template, request, url_for

from varasto import Varasto

app = Flask(__name__)
varastot = []


@app.get("/")
def index():
    """Show all warehouses and the warehouse creation form."""
    return render_template("index.html", varastot=varastot)


@app.post("/varastot")
def luo_varasto():
    """Create a warehouse and return to the front page."""
    nimi = request.form["nimi"]
    tilavuus = float(request.form["tilavuus"])
    varastot.append({"nimi": nimi, "varasto": Varasto(tilavuus)})
    return redirect(url_for("index"))


@app.post("/varastot/<int:varasto_id>/lisaa")
def lisaa_varastoon(varasto_id):
    """Add goods to the selected warehouse."""
    maara = float(request.form["maara"])
    varastot[varasto_id]["varasto"].lisaa_varastoon(maara)
    return redirect(url_for("index"))


@app.post("/varastot/<int:varasto_id>/ota")
def ota_varastosta(varasto_id):
    """Remove goods from the selected warehouse."""
    maara = float(request.form["maara"])
    varastot[varasto_id]["varasto"].ota_varastosta(maara)
    return redirect(url_for("index"))
