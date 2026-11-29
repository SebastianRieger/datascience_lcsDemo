import pytest
from helpers import make_classifier

from lcs_demo.xcs.matching import does_match, is_more_general


def test_hash_matches_both_values() -> None:
    cl = make_classifier("1#0")
    assert does_match(cl, "100") and does_match(cl, "110")
    assert not does_match(cl, "111")


def test_wrong_length_raises() -> None:
    with pytest.raises(ValueError):
        does_match(make_classifier("1#0"), "10")


def test_is_more_general() -> None:
    assert is_more_general(make_classifier("1##"), make_classifier("10#"))
    assert not is_more_general(make_classifier("10#"), make_classifier("1##"))
    assert not is_more_general(make_classifier("1##"), make_classifier("1##"))
    assert not is_more_general(make_classifier("0##"), make_classifier("10#"))
