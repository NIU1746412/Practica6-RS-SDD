import pytest

from src.joc import Carta, ha_de_demanar


@pytest.mark.parametrize('personalitat,ma,visible,demana', [
    ('PRUDENT', '9,5', '10', True),
    ('PRUDENT', '10,5', '6', False),
    ('PRUDENT', 'A,5', '10', True),
    ('PRUDENT', 'A,6', '10', True),
    ('PRUDENT', 'A,7', '10', False),
    ('AGRESSIU', '10,7', '9', True),
    ('AGRESSIU', '10,7', '5', False),
    ('AGRESSIU', 'A,7', '5', True),
    ('AGRESSIU', 'A,8', '5', False),
    ('AGRESSIU', '10,8', 'A', True),
    ('AGRESSIU', '10,8', '6', False),
    ('AGRESSIU', '10,8', '7', True),
    ('AGRESSIU', '10,9', '10', False),
    ('PRUDENT', 'A,K', '9', False),
    ('AGRESSIU', 'K,Q,8', '9', False),
])
def test_guardes_gs23(personalitat, ma, visible, demana):
    cartes = [Carta('cors', v) for v in ma.split(',')]
    assert ha_de_demanar(personalitat, cartes, Carta('piques', visible)) is demana
