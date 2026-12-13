def test_vista_publica_seients_i_carta_oculta(app_baralles):
    app = app_baralles(['10,9,4,8,7,2,6,K'])
    client = app.test_client()
    inici = client.get('/api/estat').get_json()
    assert inici['bots'] == []
    configurada = client.post('/api/taula', json={'revisio': inici['revisio'], 'bots': 2}).get_json()
    assert [b['personalitat'] for b in configurada['bots']] == ['PRUDENT', 'AGRESSIU']
    assert all(b['cartes'] == [] and b['aposta_meitats'] == 0 for b in configurada['bots'])
    torn = client.post('/api/ronda', json={'revisio': configurada['revisio'], 'aposta': 10}).get_json()
    assert torn['cartes_restants'] == 44
    assert [b['punts'] for b in torn['bots']] == [11, 10]
    assert [b['saldo_meitats'] for b in torn['bots']] == [1980, 1900]
    assert torn['crupier']['cartes'] == [{'valor': '8', 'pal': 'cors'}]
    assert torn['crupier']['punts'] == 8 and torn['crupier']['ocultes'] == 1
    assert set(torn['bots'][0]) == {
        'seient', 'nom', 'personalitat', 'estat', 'cartes', 'punts',
        'aposta_meitats', 'saldo_meitats', 'resultat', 'comptadors',
    }


def test_retirada_reinici_i_aillament_public(app_baralles):
    app = app_baralles(['10,9,4,8,7,2,6,K'])
    a, b = app.test_client(), app.test_client()
    inici = a.get('/api/estat').get_json()
    preparada = a.post('/api/taula', json={'revisio': inici['revisio'], 'bots': 2}).get_json()
    sessio = app.extensions['magatzem_sessions'].obtenir(a.get_cookie('sessio').value)
    sessio.bots[2].saldo_meitats = 60
    torn = a.post('/api/ronda', json={'revisio': preparada['revisio'], 'aposta': 10}).get_json()
    retirat = torn['bots'][1]
    assert retirat['estat'] == 'RETIRAT'
    assert retirat['cartes'] == [] and retirat['punts'] == 0
    assert retirat['aposta_meitats'] == 0 and retirat['resultat'] is None
    assert retirat['comptadors']['jugades'] == 0
    assert torn['cartes_restants'] == 46
    assert b.get('/api/estat').get_json()['bots'] == []
    resolta = a.post('/api/plantar', json={'revisio': torn['revisio']}).get_json()
    reinici = a.post('/api/reiniciar', json={'revisio': resolta['revisio']}).get_json()
    assert len(reinici['bots']) == 2
    assert all(bot['saldo_meitats'] == 2000 and bot['estat'] == 'ESPERANT' for bot in reinici['bots'])
