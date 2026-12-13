import pytest

from src.app import create_app


@pytest.fixture()
def app():
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    return aplicacio


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def app_baralles():
    from src.joc import Baralla, crear_baralla

    def crear(prefixos):
        baralles = []
        for prefix in prefixos:
            disponibles = crear_baralla()
            inicials = []
            for valor in prefix.split(","):
                carta = next(c for c in disponibles if c.valor == valor.strip())
                disponibles.remove(carta)
                inicials.append(carta)
            baralles.append(inicials + disponibles)
        pendents = iter(baralles)
        aplicacio = create_app(baralla_factory=lambda: Baralla(next(pendents)))
        aplicacio.config.update(TESTING=True)
        return aplicacio

    return crear


@pytest.fixture()
def jugar_ronda():
    def jugar(client, aposta=10):
        estat = client.get('/api/estat').get_json()
        resposta = client.post('/api/ronda', json={
            'revisio': estat['revisio'], 'aposta': aposta,
        })
        assert resposta.status_code == 200
        dades = resposta.get_json()
        if dades['estat'] == 'TORN_JUGADOR':
            resposta = client.post('/api/plantar', json={'revisio': dades['revisio']})
            assert resposta.status_code == 200
            dades = resposta.get_json()
        return dades

    return jugar
