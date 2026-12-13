import pytest


def test_reinici_neteja_sessio_i_invalida_peticions(app_baralles, jugar_ronda):
    app = app_baralles(['A,10,K,9', '10,10,8,7'])
    client = app.test_client()
    resolta = jugar_ronda(client, 11)
    resposta = client.post('/api/reiniciar', json={'revisio': resolta['revisio']})
    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades['estat'] == 'PREPARADA'
    assert dades['saldo_meitats'] == 2000
    assert dades['historial'] == []
    assert dades['estadistiques']['jugades'] == 0
    assert dades['revisio'] == resolta['revisio'] + 1
    assert client.post('/api/ronda', json={
        'revisio': resolta['revisio'], 'aposta': 10,
    }).status_code == 409
    torn = client.post('/api/ronda', json={
        'revisio': dades['revisio'], 'aposta': 10,
    }).get_json()
    assert client.post('/api/reiniciar', json={
        'revisio': torn['revisio'],
    }).status_code == 409
    assert client.get('/api/estat').get_json() == torn


@pytest.mark.parametrize('saldo,permes', [(0, False), (19, False), (20, True)])
def test_limit_saldo_i_reinici(app_baralles, saldo, permes):
    app = app_baralles(['10,10,8,7'])
    client = app.test_client()
    inici = client.get('/api/estat').get_json()
    sessio = app.extensions['magatzem_sessions'].obtenir(client.get_cookie('sessio').value)
    sessio.saldo_meitats = saldo
    resposta = client.post('/api/ronda', json={
        'revisio': inici['revisio'], 'aposta': 10,
    })
    assert resposta.status_code == (200 if permes else 400)
    if not permes:
        assert sessio.saldo_meitats == saldo
        assert client.post('/api/reiniciar', json={
            'revisio': inici['revisio'],
        }).get_json()['saldo_meitats'] == 2000
