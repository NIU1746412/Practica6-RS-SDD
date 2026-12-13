from flask import Flask, jsonify, render_template, request

from src.sessions import MagatzemSessions

COOKIE_SESSIO = "sessio"


def create_app():
    app = Flask(__name__)
    if app.config.get("SECRET_KEY") is None:
        app.config["SECRET_KEY"] = "desenvolupament"

    magatzem = MagatzemSessions()
    app.extensions["magatzem_sessions"] = magatzem

    @app.get("/")
    def inici():
        return render_template("index.html")

    @app.get("/api/estat")
    def estat():
        sessio, creada = _obtenir_o_crear_sessio(magatzem)
        with sessio.bloqueig:
            dades = vista_publica(sessio)

        resposta = jsonify(dades)
        if creada:
            resposta.set_cookie(
                COOKIE_SESSIO,
                sessio.identificador,
                httponly=True,
                samesite="Lax",
                path="/",
            )
        return resposta

    return app


def _obtenir_o_crear_sessio(magatzem):
    identificador = request.cookies.get(COOKIE_SESSIO)
    sessio = magatzem.obtenir(identificador)
    if sessio is None:
        return magatzem.crear(), True
    return sessio, False


def vista_publica(sessio):
    if sessio.ronda is not None:
        return sessio.ronda.vista_publica()
    return vista_inicial(sessio.revisio)


def vista_inicial(revisio=0):
    return {
        "estat": "PREPARADA",
        "revisio": revisio,
        "jugador": {"cartes": [], "punts": 0},
        "crupier": {"cartes": [], "punts": 0, "ocultes": 0},
        "resultat": None,
        "cartes_restants": None,
    }
