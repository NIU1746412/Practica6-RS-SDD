def test_historial_complet_ordenat_i_persistent(app_baralles, jugar_ronda):
    app = app_baralles(['10,10,10,8', 'A,10,K,9'])
    client = app.test_client()
    assert client.get('/api/estat').get_json()['historial'] == []
    primera = jugar_ronda(client)
    assert primera['historial'] == [{
        'numero': 1, 'punts_jugador': 20, 'punts_crupier': 18,
        'resultat': {'tipus': 'victoria', 'motiu': 'comparacio'},
        'natural': False, 'aposta_meitats': 20,
        'benefici_net_meitats': 20, 'saldo_final_meitats': 2020,
    }]
    client.post('/api/nova-ronda', json={'revisio': primera['revisio']})
    segona = jugar_ronda(client, 11)
    assert [r['numero'] for r in segona['historial']] == [2, 1]
    assert segona['historial'][0]['benefici_net_meitats'] == 33
    assert segona['historial'][0]['natural'] is True
    assert segona['historial'][0]['saldo_final_meitats'] == 2053
    assert client.get('/api/estat').get_json()['historial'] == segona['historial']
    assert client.post('/api/plantar', json={
        'revisio': segona['revisio'],
    }).status_code == 409
    assert len(client.get('/api/estat').get_json()['historial']) == 2
    preparada = client.post('/api/nova-ronda', json={
        'revisio': segona['revisio'],
    }).get_json()
    assert preparada['historial'] == segona['historial']


def test_historial_no_registra_rondes_obertes_i_ailla_clients(app_baralles):
    app = app_baralles(['10,10,8,7'])
    a, b = app.test_client(), app.test_client()
    inici = a.get('/api/estat').get_json()
    torn = a.post('/api/ronda', json={
        'revisio': inici['revisio'], 'aposta': 10,
    }).get_json()
    assert torn['historial'] == []
    assert b.get('/api/estat').get_json()['historial'] == []
