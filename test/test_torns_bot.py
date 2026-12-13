import pytest

from src.joc import Baralla, Bot, Carta, Ronda, calcular_punts


@pytest.mark.parametrize('seient,ma,visible,seguents,punts,robatoris', [
    (1, '9,5', '10', '3', 17, 1),
    (1, '10,5', '6', '2', 15, 0),
    (1, 'A,5', '10', '2', 18, 1),
    (1, 'A,6', '10', 'K', 17, 1),
    (1, 'A,7', '10', '2', 18, 0),
    (2, '10,7', '9', '2', 19, 1),
    (2, '10,7', '5', '2', 17, 0),
    (2, 'A,7', '5', '2', 20, 1),
    (2, 'A,8', '5', '2', 19, 0),
    (2, '10,8', 'A', 'K', 28, 1),
    (2, '10,8', '6', '2', 18, 0),
    (2, '10,8', '7', 'A', 19, 1),
    (2, '10,9', '10', '2', 19, 0),
    (1, 'A,K', '9', '2', 21, 0),
])
def test_torns_complets_de_totes_les_files_gs23(seient, ma, visible, seguents, punts, robatoris):
    bot = Bot(seient)
    bot.apostar()
    bot.cartes = [Carta('cors', v) for v in ma.split(',')]
    cartes = [Carta('piques', v) for v in seguents.split(',')]
    baralla = Baralla(cartes)
    bot.jugar(baralla, Carta('diamants', visible))
    assert calcular_punts(bot.cartes) == punts
    assert baralla.cartes_restants == len(cartes) - robatoris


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
