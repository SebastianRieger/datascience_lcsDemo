import numpy as np

from lcs_demo.xcs.classifier import Classifier


def rng() -> np.random.Generator:
    return np.random.default_rng(0)


def make_classifier(
    condition: str = "###",
    action: int = 0,
    *,
    prediction: float = 0.0,
    error: float = 0.0,
    fitness: float = 0.5,
    experience: int = 0,
    time_stamp: int = 0,
    action_set_size: float = 1.0,
    numerosity: int = 1,
) -> Classifier:
    return Classifier(
        condition,
        action,
        prediction,
        error,
        fitness,
        experience,
        time_stamp,
        action_set_size,
        numerosity,
    )
