import pytest
from helpers import make_classifier

from lcs_demo.xcs.stats import hash_share, mean_error


def test_hash_share_is_weighted_by_numerosity() -> None:
    population = [make_classifier("##0000", numerosity=3), make_classifier("000000", numerosity=1)]
    assert hash_share(population) == pytest.approx(0.25)


def test_mean_error_is_weighted_by_numerosity() -> None:
    population = [make_classifier(error=10, numerosity=3), make_classifier(error=2)]
    assert mean_error(population) == pytest.approx(8.0)


def test_empty_population() -> None:
    assert (hash_share([]), mean_error([])) == (0.0, 0.0)
