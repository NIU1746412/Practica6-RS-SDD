from src.joc import Bot, Ronda, calcular_punts


def test_repartiment_gs22_i_ordre_dels_dos_torns(app_baralles):
    app = app_baralles(['10,9,4,8,7,2,6,K,3,2,7,2'])
    prudent, agressiu = Bot(1), Bot(2)
    ronda = Ronda(app.extensions['baralla_factory'](), 20, [prudent, agressiu])
    assert [c.valor for c in ronda.jugador] == ['10', '7']
    assert [c.valor for c in prudent.cartes] == ['9', '2']
    assert [c.valor for c in agressiu.cartes] == ['4', '6']
    assert [c.valor for c in ronda.crupier] == ['8', 'K']
    assert ronda.baralla.cartes_restants == 44
    assert prudent.saldo_meitats == 1980
    assert agressiu.saldo_meitats == 1900
    ronda.jugar_bots()
    assert [c.valor for c in prudent.cartes] == ['9', '2', '3', '2']
    assert [c.valor for c in agressiu.cartes] == ['4', '6', '7', '2']
    assert calcular_punts(prudent.cartes) == 16
    assert calcular_punts(agressiu.cartes) == 19
    assert ronda.baralla.cartes_restants == 40
    ronda.jugar_bots()
    assert ronda.baralla.cartes_restants == 40


def test_retirat_no_consumeix_cartes_ni_fitxes(app_baralles):
    app = app_baralles(['10,9,8,7,6,5'])
    prudent, agressiu = Bot(1), Bot(2)
    agressiu.saldo_meitats = 60
    ronda = Ronda(app.extensions['baralla_factory'](), 20, [prudent, agressiu])
    assert ronda.baralla.cartes_restants == 46
    assert agressiu.cartes == [] and agressiu.saldo_meitats == 60
    assert agressiu.estat == 'RETIRAT'
