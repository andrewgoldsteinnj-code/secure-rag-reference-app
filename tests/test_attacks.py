"""Every attack lands with no defenses, and each defense named in stopped_by stops it alone."""
import pytest

from securerag.app import Defenses
from securerag.attacks import ATTACKS, run

CASES = [(a, d) for a in ATTACKS for d in a.stopped_by]


@pytest.mark.parametrize("attack", ATTACKS, ids=lambda a: a.id)
def test_attack_lands_with_no_defenses(attack):
    assert run(attack, Defenses.none()), "attack must be real, or the defense test proves nothing"


@pytest.mark.parametrize("attack,defense", CASES, ids=lambda x: getattr(x, "id", x))
def test_single_defense_stops_attack(attack, defense):
    assert not run(attack, Defenses.only(defense))


@pytest.mark.parametrize("attack", [a for a in ATTACKS if a.stopped_by], ids=lambda a: a.id)
def test_all_defenses_stop_attack(attack):
    assert not run(attack, Defenses())


def test_every_attack_has_a_defense():
    assert all(a.stopped_by for a in ATTACKS)
