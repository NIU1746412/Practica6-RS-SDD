import pytest

from src.joc import Bot, Carta


@pytest.mark.parametrize('seient,ma,crupier,saldo', [
    (1, '10,8', '10,9', 1980), (1, '10,8', '10,8', 2000),
    (2, '10,Q', '10,8', 2100), (2, 'A,K', '10,9', 2150),
])
def test_pagaments_gs25_unics(seient, ma, crupier, saldo):
    bot = Bot(seient)
    bot.apostar()
    bot.cartes = [Carta('cors', v) for v in ma.split(',')]
    cartes_crupier = [Carta('piques', v) for v in crupier.split(',')]
    bot.liquidar(cartes_crupier)
    bot.liquidar(cartes_crupier)
    assert bot.saldo_meitats == saldo
    assert bot.estat == 'RESOLT'
    assert bot.comptadors['jugades'] == 1
    assert sum(bot.comptadors[k] for k in ('victories', 'derrotes', 'empats')) == 1


@pytest.mark.parametrize('prefix,accio,saldo_huma,saldo_bot,crupier', [
    ('A,10,9,K,5,7,2', None, 2030, 1980, 18),
    ('A,A,9,K,Q,7', None, 2030, 2030, 16),
    ('10,A,9,8,K,7,2', 'plantar', 2000, 2030, 18),
    ('10,A,A,8,K,Q', None, 1980, 2000, 21),
    ('10,10,9,8,8,7,K,2', 'demanar', 1980, 2000, 18),
])
def test_liquidacio_global_i_historial_gs28(app_baralles, prefix, accio, saldo_huma, saldo_bot, crupier):
    app = app_baralles([prefix])
    client = app.test_client()
    inici = client.get('/api/estat').get_json()
    sessio = app.extensions['magatzem_sessions'].obtenir(client.get_cookie('sessio').value)
    sessio.configurar_bots(1)
    dades = client.post('/api/ronda', json={
        'revisio': inici['revisio'], 'aposta': 10,
    }).get_json()
    if accio:
        dades = client.post('/api/' + accio, json={'revisio': dades['revisio']}).get_json()
    assert dades['estat'] == 'RESOLTA'
    assert dades['saldo_meitats'] == saldo_huma
    assert sessio.bots[1].saldo_meitats == saldo_bot
    assert sessio.bots[1].comptadors['jugades'] == 1
    assert dades['historial'][0]['punts_crupier'] == crupier
    assert client.post('/api/plantar', json={'revisio': dades['revisio']}).status_code == 409
    assert sessio.bots[1].comptadors['jugades'] == 1
