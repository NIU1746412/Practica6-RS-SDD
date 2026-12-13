import threading

import pytest


@pytest.mark.parametrize('valor', [-1, 3, 1.0, 1.5, True, None, [], '1'])
def test_config_invalida_sense_canvis(client, valor):
    inici = client.get('/api/estat').get_json()
    resposta = client.post('/api/taula', json={'revisio': inici['revisio'], 'bots': valor})
    assert resposta.status_code == 400
    assert resposta.get_json() == {'error': 'Configuracio de bots invalida'}
    assert client.get('/api/estat').get_json() == inici


def test_config_preserva_dades_i_rebutja_fora_de_preparada(app_baralles):
    app = app_baralles(['10,9,4,8,7,2,6,K'])
    client = app.test_client()
    inici = client.get('/api/estat').get_json()
    primera = client.post('/api/taula', json={'revisio': inici['revisio'], 'bots': 2})
    assert primera.status_code == 200
    sessio = app.extensions['magatzem_sessions'].obtenir(client.get_cookie('sessio').value)
    segon = sessio.bots[2]
    segon.saldo_meitats = 60
    segon.retirat = True
    segon.preparar()
    for nombre in [0, 2, 2]:
        dades = client.get('/api/estat').get_json()
        assert client.post('/api/taula', json={
            'revisio': dades['revisio'], 'bots': nombre,
        }).status_code == 200
    assert sessio.bots[2] is segon and segon.saldo_meitats == 60 and segon.retirat
    assert sessio.saldo_meitats == 2000
    dades = client.get('/api/estat').get_json()
    torn = client.post('/api/ronda', json={'revisio': dades['revisio'], 'aposta': 10}).get_json()
    assert client.post('/api/taula', json={'revisio': torn['revisio'], 'bots': 0}).status_code == 409
    resolta = client.post('/api/plantar', json={'revisio': torn['revisio']}).get_json()
    assert client.post('/api/taula', json={'revisio': resolta['revisio'], 'bots': 0}).status_code == 409


def test_config_simultania_i_prioritat_errors(app):
    client = app.test_client()
    inici = client.get('/api/estat').get_json()
    cookie = client.get_cookie('sessio').value
    barrera = threading.Barrier(2)
    codis = []

    def configurar():
        altre = app.test_client()
        altre.set_cookie('sessio', cookie)
        barrera.wait(timeout=5)
        codis.append(altre.post('/api/taula', json={
            'revisio': inici['revisio'], 'bots': 2,
        }).status_code)

    fils = [threading.Thread(target=configurar) for _ in range(2)]
    for fil in fils:
        fil.start()
    for fil in fils:
        fil.join(timeout=10)
    assert sorted(codis) == [200, 409]
    assert client.post('/api/taula', json={'revisio': 0, 'bots': -1}).status_code == 409
    assert client.post('/api/taula', json={'revisio': True, 'bots': -1}).status_code == 400
