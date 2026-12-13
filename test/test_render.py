def test_la_pagina_enllaca_estil_i_modul_de_joc(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    html = resposta.get_data(as_text=True)
    assert "/static/estil.css" in html
    assert "/static/joc.js" in html
    assert 'type="module"' in html


def test_els_recursos_de_render_es_serveixen(client):
    estil = client.get("/static/estil.css")

    assert estil.status_code == 200
    assert estil.mimetype == "text/css"
    assert estil.get_data(as_text=True).strip()

    render = client.get("/static/render.js")

    assert render.status_code == 200
    assert "javascript" in render.mimetype
    assert render.get_data(as_text=True).strip()


def test_els_moduls_de_transport_i_joc_es_serveixen(client):
    for ruta in ("/static/api.js", "/static/joc.js"):
        resposta = client.get(ruta)

        assert resposta.status_code == 200
        assert "javascript" in resposta.mimetype
        assert resposta.get_data(as_text=True).strip()


def test_la_pagina_declara_una_icona_local_sense_demanar_favicon_ico(client):
    html = client.get("/").get_data(as_text=True)

    assert 'rel="icon"' in html
    assert "data:image/svg+xml" in html


def test_la_interficie_inclou_regions_amb_etiquetes_i_aria_live(client):
    html = client.get("/").get_data(as_text=True)

    assert 'role="img"' in html
    assert 'aria-label="Taula de blackjack"' in html
    assert 'aria-live="polite"' in html
    assert 'aria-atomic="true"' in html
    assert 'aria-label="Controls de la ronda"' in html
    for etiqueta in ("Repartir", "Demanar", "Plantar-se", "Nova ronda"):
        assert etiqueta in html
