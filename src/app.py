from flask import Flask, jsonify, render_template


def create_app():
    app = Flask(__name__)
    app.config.setdefault("SECRET_KEY", "desenvolupament")

    @app.get("/")
    def inici():
        return render_template("index.html")

    @app.get("/api/estat")
    def estat():
        return jsonify(vista_inicial())

    return app


def vista_inicial():
    return {
        "estat": "PREPARADA",
        "revisio": 0,
        "jugador": {"cartes": [], "punts": 0},
        "crupier": {"cartes": [], "punts": 0, "ocultes": 0},
        "resultat": None,
        "cartes_restants": None,
    }
