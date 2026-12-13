def test_la_pagina_enllaca_estil_i_modul_de_renderitzacio(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    html = resposta.get_data(as_text=True)
    assert "/static/estil.css" in html
    assert "/static/render.js" in html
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
