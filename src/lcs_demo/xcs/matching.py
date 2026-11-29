"""Matching und Allgemeinheit von Bedingungen."""

from lcs_demo.xcs.classifier import Classifier


def does_match(classifier: Classifier, situation: str) -> bool:
    """Butz & Wilson, DOES MATCH: Jede Stelle ist # oder gleich dem Zustand."""
    if len(classifier.condition) != len(situation):
        raise ValueError(
            f"Zustand {situation!r} passt nicht zur Bedingungslänge {len(classifier.condition)}."
        )
    return all(c in ("#", s) for c, s in zip(classifier.condition, situation, strict=True))


def is_more_general(general: Classifier, specific: Classifier) -> bool:
    """Butz & Wilson, IS MORE GENERAL: echt mehr # und sonst dieselben Stellen."""
    if general.condition.count("#") <= specific.condition.count("#"):
        return False
    return all(g in ("#", s) for g, s in zip(general.condition, specific.condition, strict=True))
