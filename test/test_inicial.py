def test_arrel_mostra_canvas_i_controls(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert resposta.mimetype == "text/html"

    html = resposta.get_data(as_text=True)
    assert "<canvas" in html
    assert 'id="taula"' in html
    assert 'id="resum"' in html

    for etiqueta in ("Repartir", "Demanar", "Plantar-se", "Nova ronda", "Regles"):
        assert etiqueta in html

    assert 'aria-live="polite"' in html
    assert 'aria-label="Taula de blackjack"' in html


def test_estat_inicial_es_preparada_i_buit(client):
    resposta = client.get("/api/estat")

    assert resposta.status_code == 200

    dades = resposta.get_json()
    assert dades["estat"] == "PREPARADA"
    assert isinstance(dades["revisio"], int)
    assert not isinstance(dades["revisio"], bool)
    assert dades["jugador"] == {"cartes": [], "punts": 0}
    assert dades["crupier"] == {"cartes": [], "punts": 0, "ocultes": 0}
    assert dades["resultat"] is None
    assert dades["cartes_restants"] is None
    assert dades["saldo_meitats"] == 2000
    assert dades["aposta_meitats"] == 0


def test_consultar_estat_no_incrementa_la_revisio(client):
    primera = client.get("/api/estat").get_json()
    segona = client.get("/api/estat").get_json()

    assert segona["revisio"] == primera["revisio"]
