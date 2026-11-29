import pytest
from multiplexer import train_run


@pytest.mark.acceptance
def test_six_multiplexer_accuracy() -> None:
    finals = [train_run(seed)[-1].accuracy for seed in range(10)]
    assert sum(finals) / len(finals) >= 0.95, finals
