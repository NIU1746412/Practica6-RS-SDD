from flask import Flask, jsonify, render_template, request

from src.joc import Baralla, Estadistiques, Ronda, es_natural
from src.sessions import MagatzemSessions

COOKIE_SESSIO = "sessio"


def create_app(baralla_factory=None):
    app = Flask(__name__)
    if app.config.get("SECRET_KEY") is None:
        app.config["SECRET_KEY"] = "desenvolupament"

    if baralla_factory is None:
        baralla_factory = _baralla_barrejada
    app.extensions["baralla_factory"] = baralla_factory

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

    @app.post("/api/ronda")
    def iniciar_ronda():
        dades = request.get_json(silent=True)
        if not isinstance(dades, dict) or not _revisio_valida(
            dades.get("revisio")
        ):
            return jsonify(error="Peticio invalida"), 400

        sessio = _obtenir_sessio(magatzem)
        if sessio is None:
            return jsonify(error="Accio no permesa"), 409

        with sessio.bloqueig:
            if (
                dades["revisio"] != sessio.revisio
                or sessio.ronda is not None
            ):
                return jsonify(error="Accio no permesa"), 409

            aposta_meitats = _validar_aposta(
                dades.get("aposta"), sessio.saldo_meitats
            )
            if aposta_meitats is None:
                return jsonify(error="Aposta invalida"), 400

            sessio.saldo_meitats -= aposta_meitats
            sessio.ronda = Ronda(
                app.extensions["baralla_factory"](), aposta_meitats,
                sessio.bots_habilitats(),
            )
            _liquidar_ronda(sessio)
            sessio.revisio += 1
            return jsonify(vista_publica(sessio))

    def executar_accio(accio):
        dades = request.get_json(silent=True)
        if not isinstance(dades, dict) or not _revisio_valida(
            dades.get("revisio")
        ):
            return jsonify(error="Peticio invalida"), 400

        sessio = _obtenir_sessio(magatzem)
        if sessio is None:
            return jsonify(error="Accio no permesa"), 409

        with sessio.bloqueig:
            if dades["revisio"] != sessio.revisio or not accio(sessio):
                return jsonify(error="Accio no permesa"), 409
            _liquidar_ronda(sessio)
            sessio.revisio += 1
            return jsonify(vista_publica(sessio))

    @app.post("/api/demanar")
    def demanar_carta():
        return executar_accio(_accio_demanar)

    @app.post("/api/plantar")
    def plantar_jugador():
        return executar_accio(_accio_plantar)

    @app.post("/api/nova-ronda")
    def nova_ronda():
        return executar_accio(_accio_nova_ronda)

    @app.post("/api/reiniciar")
    def reiniciar_sessio():
        return executar_accio(_accio_reiniciar)

    @app.post("/api/taula")
    def configurar_taula():
        dades = request.get_json(silent=True)
        if not isinstance(dades, dict) or not _revisio_valida(dades.get("revisio")):
            return jsonify(error="Peticio invalida"), 400
        sessio = _obtenir_sessio(magatzem)
        if sessio is None:
            return jsonify(error="Accio no permesa"), 409
        with sessio.bloqueig:
            if dades["revisio"] != sessio.revisio or sessio.ronda is not None:
                return jsonify(error="Accio no permesa"), 409
            nombre = dades.get("bots")
            if not _revisio_valida(nombre) or not 0 <= nombre <= 2:
                return jsonify(error="Configuracio de bots invalida"), 400
            sessio.configurar_bots(nombre)
            sessio.revisio += 1
            return jsonify(vista_publica(sessio))

    return app


def _baralla_barrejada():
    baralla = Baralla()
    baralla.barrejar()
    return baralla


def _revisio_valida(valor):
    return isinstance(valor, int) and not isinstance(valor, bool)


def _validar_aposta(valor, saldo_meitats):
    if not isinstance(valor, int) or isinstance(valor, bool):
        return None
    if valor < 10:
        return None
    aposta_meitats = valor * 2
    if aposta_meitats > saldo_meitats:
        return None
    return aposta_meitats


def _obtenir_sessio(magatzem):
    identificador = request.cookies.get(COOKIE_SESSIO)
    return magatzem.obtenir(identificador)


def _obtenir_o_crear_sessio(magatzem):
    sessio = _obtenir_sessio(magatzem)
    if sessio is None:
        return magatzem.crear(), True
    return sessio, False


def _accio_demanar(sessio):
    if sessio.ronda is None:
        return False
    return sessio.ronda.demanar()


def _accio_plantar(sessio):
    if sessio.ronda is None:
        return False
    return sessio.ronda.plantar()


def _accio_nova_ronda(sessio):
    if sessio.ronda is None or sessio.ronda.estat != "RESOLTA":
        return False
    sessio.ronda = None
    for bot in sessio.bots.values():
        bot.preparar()
    return True


def _accio_reiniciar(sessio):
    if sessio.ronda is not None and sessio.ronda.estat != "RESOLTA":
        return False
    sessio.ronda = None
    sessio.saldo_meitats = 2000
    sessio.estadistiques = Estadistiques()
    sessio.historial = []
    for bot in sessio.bots.values():
        bot.reiniciar()
    return True


def _liquidar_ronda(sessio):
    ronda = sessio.ronda
    if ronda is None or ronda.liquidada or ronda.estat != "RESOLTA":
        return
    sessio.saldo_meitats += ronda.retorn_brut_meitats()
    sessio.estadistiques.registrar(
        ronda.resultat, es_natural(ronda.jugador)
    )
    for bot in ronda.participants_bot:
        bot.liquidar(ronda.crupier)
    sessio.historial.insert(0, {
        "numero": sessio.estadistiques.jugades,
        "punts_jugador": ronda.punts_jugador(),
        "punts_crupier": ronda.punts_crupier(),
        "resultat": dict(ronda.resultat),
        "natural": es_natural(ronda.jugador),
        "aposta_meitats": ronda.aposta_meitats,
        "benefici_net_meitats": ronda.benefici_net_meitats(),
        "saldo_final_meitats": sessio.saldo_meitats,
    })
    ronda.liquidada = True


def vista_publica(sessio):
    if sessio.ronda is not None:
        dades = sessio.ronda.vista_publica()
        dades["revisio"] = sessio.revisio
        dades["saldo_meitats"] = sessio.saldo_meitats
        dades["estadistiques"] = sessio.estadistiques.a_diccionari()
        dades["historial"] = list(sessio.historial)
        dades["bots"] = [b.vista_publica() for b in sessio.bots_habilitats()]
        return dades
    dades = vista_inicial(
        sessio.revisio, sessio.saldo_meitats, sessio.estadistiques,
        sessio.historial,
    )
    dades["bots"] = [b.vista_publica() for b in sessio.bots_habilitats()]
    return dades


def vista_inicial(revisio=0, saldo_meitats=2000, estadistiques=None, historial=None):
    if estadistiques is None:
        estadistiques = Estadistiques()
    return {
        "estat": "PREPARADA",
        "revisio": revisio,
        "jugador": {"cartes": [], "punts": 0},
        "crupier": {"cartes": [], "punts": 0, "ocultes": 0},
        "resultat": None,
        "cartes_restants": None,
        "saldo_meitats": saldo_meitats,
        "aposta_meitats": 0,
        "estadistiques": estadistiques.a_diccionari(),
        "historial": list(historial or []),
    }
