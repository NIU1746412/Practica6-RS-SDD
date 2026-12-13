import pytest

from src.joc import Bot, Carta, Ronda, calcular_punts


def test_huma_passat_no_atura_bot_ni_crupier(app_baralles):
    app = app_baralles(['10,10,9,8,8,7,K,2'])
    bot = Bot(1)
    ronda = Ronda(app.extensions['baralla_factory'](), 20, [bot])
    ronda.demanar()
    assert ronda.estat == 'RESOLTA'
    assert ronda.punts_jugador() == 28
    assert calcular_punts(bot.cartes) == 18
    assert ronda.punts_crupier() == 18
    assert ronda.baralla.cartes_restants == 44


@pytest.mark.parametrize('huma_passat,bot_passat,final', [
    (False, False, 18), (True, False, 18),
    (False, True, 18), (True, True, 16),
])
def test_quatre_combinacions_de_mans_pendents(app_baralles, huma_passat, bot_passat, final):
    app = app_baralles(['10,10,9,8,8,7,2'])
    bot = Bot(1)
    ronda = Ronda(app.extensions['baralla_factory'](), 20, [bot])
    if huma_passat:
        ronda.jugador.append(Carta('piques', 'K'))
    if bot_passat:
        bot.cartes.append(Carta('piques', '6'))
    bot.estat = 'PASSAT' if bot_passat else 'PLANTAT'
    ronda.plantar()
    assert ronda.punts_crupier() == final


@pytest.mark.parametrize('prefix,crupier,restants', [
    ('A,10,9,K,5,7,2', 18, 45),
    ('A,A,9,K,Q,7', 16, 46),
    ('10,A,A,8,K,Q', 21, 46),
])
def test_naturals_tanquen_automaticament_sense_blocar(app_baralles, prefix, crupier, restants):
    app = app_baralles([prefix])
    ronda = Ronda(app.extensions['baralla_factory'](), 20, [Bot(1)])
    assert ronda.estat == 'RESOLTA'
    assert ronda.punts_crupier() == crupier
    assert ronda.baralla.cartes_restants == restants


def test_natural_bot_espera_huma_i_no_necessita_robar(app_baralles):
    app = app_baralles(['10,A,9,8,K,7,2'])
    bot = Bot(1)
    ronda = Ronda(app.extensions['baralla_factory'](), 20, [bot])
    assert ronda.estat == 'TORN_JUGADOR'
    assert bot.estat == 'PLANTAT' and bot.resultat is None
    ronda.plantar()
    assert len(bot.cartes) == 2
    assert ronda.punts_crupier() == 18
