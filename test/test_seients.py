import pytest

from src.joc import Bot
from src.sessions import Sessio


@pytest.mark.parametrize('seient,saldo,participa', [
    (1, 19, False), (1, 20, True), (2, 99, False), (2, 100, True),
])
def test_limit_aposta_fixa_i_retirada(seient, saldo, participa):
    bot = Bot(seient)
    bot.saldo_meitats = saldo
    assert bot.apostar() is participa
    assert bot.saldo_meitats == saldo - (bot.aposta_fixa_meitats if participa else 0)
    if not participa:
        assert bot.estat == 'RETIRAT'
        assert bot.cartes == []
        assert bot.comptadors['jugades'] == 0


def test_desactivar_conserva_i_reinici_restableix_tambe_amagats():
    sessio = Sessio('prova')
    sessio.configurar_bots(2)
    primer, segon = sessio.bots_habilitats()
    segon.saldo_meitats = 60
    assert segon.apostar() is False
    primer.comptadors['jugades'] = 3
    sessio.configurar_bots(0)
    assert sessio.bots_habilitats() == []
    sessio.configurar_bots(2)
    assert sessio.bots_habilitats() == [primer, segon]
    assert segon.saldo_meitats == 60 and segon.retirat
    assert primer.comptadors['jugades'] == 3
    assert sessio.saldo_meitats == 2000
    assert sessio.estadistiques.jugades == 0
    sessio.configurar_bots(1)
    for bot in sessio.bots.values():
        bot.reiniciar()
    assert sessio.nombre_bots == 1
    sessio.configurar_bots(2)
    assert segon.saldo_meitats == 2000 and not segon.retirat
    assert primer.comptadors['jugades'] == 0
