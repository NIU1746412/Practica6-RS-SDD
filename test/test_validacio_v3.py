import threading


def configurar(client, nombre):
    estat = client.get('/api/estat').get_json()
    resposta = client.post('/api/taula', json={'revisio': estat['revisio'], 'bots': nombre})
    assert resposta.status_code == 200
    return resposta.get_json()


def test_doble_tancament_liquida_tota_la_taula_un_cop(app_baralles):
    app = app_baralles(['10,9,4,8,7,2,6,K,3,2,7,2'])
    client = app.test_client()
    estat = configurar(client, 2)
    torn = client.post('/api/ronda', json={'revisio': estat['revisio'], 'aposta': 10}).get_json()
    cookie = client.get_cookie('sessio').value
    barrera, codis = threading.Barrier(2), []

    def plantar():
        altre = app.test_client()
        altre.set_cookie('sessio', cookie)
        barrera.wait(timeout=5)
        codis.append(altre.post('/api/plantar', json={'revisio': torn['revisio']}).status_code)

    fils = [threading.Thread(target=plantar) for _ in range(2)]
    for fil in fils:
        fil.start()
    for fil in fils:
        fil.join(timeout=10)
    assert sorted(codis) == [200, 409]
    final = client.get('/api/estat').get_json()
    assert final['revisio'] == torn['revisio'] + 1
    assert final['saldo_meitats'] == 1980
    assert [b['saldo_meitats'] for b in final['bots']] == [1980, 2100]
    assert [b['comptadors']['jugades'] for b in final['bots']] == [1, 1]
    assert len(final['historial']) == 1


def test_aposta_humana_invalida_no_cobra_bots(client):
    inici = configurar(client, 2)
    assert client.post('/api/ronda', json={'revisio': inici['revisio'], 'aposta': 9}).status_code == 400
    assert client.get('/api/estat').get_json() == inici


def test_reinici_restableix_tambe_bot_amagat(app):
    client = app.test_client()
    configurar(client, 2)
    sessio = app.extensions['magatzem_sessions'].obtenir(client.get_cookie('sessio').value)
    segon = sessio.bots[2]
    segon.saldo_meitats = 60
    segon.retirat = True
    segon.comptadors['jugades'] = 7
    estat = configurar(client, 1)
    reinici = client.post('/api/reiniciar', json={'revisio': estat['revisio']}).get_json()
    assert len(reinici['bots']) == 1
    restaurada = configurar(client, 2)
    assert restaurada['bots'][1]['saldo_meitats'] == 2000
    assert restaurada['bots'][1]['estat'] == 'ESPERANT'
    assert restaurada['bots'][1]['comptadors']['jugades'] == 0


def test_tots_retirats_conserven_resultat_v2(app_baralles, jugar_ronda):
    sol = app_baralles(['10,9,7,K']).test_client()
    app = app_baralles(['10,9,7,K'])
    taula = app.test_client()
    configurar(taula, 2)
    sessio = app.extensions['magatzem_sessions'].obtenir(taula.get_cookie('sessio').value)
    for bot in sessio.bots.values():
        bot.saldo_meitats = 0
    a, b = jugar_ronda(sol), jugar_ronda(taula)
    for camp in ('jugador', 'crupier', 'resultat', 'saldo_meitats', 'estadistiques', 'historial', 'cartes_restants'):
        assert a[camp] == b[camp]
    assert all(bot['estat'] == 'RETIRAT' for bot in b['bots'])
