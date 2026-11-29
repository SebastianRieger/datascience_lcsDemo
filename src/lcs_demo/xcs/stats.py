"""Kennzahlen einer Population, jeweils mit der Numerosity gewichtet."""

from lcs_demo.xcs.population import Population


def mean_error(population: Population) -> float:
    total = sum(cl.numerosity for cl in population)
    return sum(cl.error * cl.numerosity for cl in population) / total if total else 0.0


def hash_share(population: Population) -> float:
    """Anteil der # an allen Stellen der Bedingungen (Maß für Generalisierung)."""
    positions = sum(len(cl.condition) * cl.numerosity for cl in population)
    hashes = sum(cl.condition.count("#") * cl.numerosity for cl in population)
    return hashes / positions if positions else 0.0
