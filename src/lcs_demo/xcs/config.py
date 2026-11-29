"""XCS-Parameter mit den Namen aus Butz & Wilson (2001)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    """Parameterübersicht des Papers. Nur die Populationsgröße N hat keine Vorgabe."""

    N: int  # maximale Populationsgröße in Mikro-Classifiern
    beta: float = 0.2  # Lernrate für p, ε, F und die Action-Set-Größe
    alpha: float = 0.1  # Genauigkeit knapp oberhalb von epsilon_0
    epsilon_0: float = 10.0  # Fehler, bis zu dem eine Regel als genau gilt
    nu: float = 5.0  # Steilheit des Genauigkeitsabfalls
    gamma: float = 0.71  # Diskontfaktor (Multi-Step)
    theta_GA: int = 25  # GA-Abstand in Zeitschritten
    chi: float = 0.8  # Crossover-Wahrscheinlichkeit
    mu: float = 0.04  # Mutationswahrscheinlichkeit je Stelle
    theta_del: int = 20  # Erfahrung, ab der niedrige Fitness die Löschung begünstigt
    delta: float = 0.1  # Anteil der mittleren Fitness, unter dem das gilt
    theta_sub: int = 20  # Erfahrung, ab der eine Regel subsumieren darf
    p_hash: float = 0.33  # Wahrscheinlichkeit für # beim Covering
    p_I: float = 0.00001  # Startwert Vorhersage
    epsilon_I: float = 0.00001  # Startwert Fehler
    F_I: float = 0.00001  # Startwert Fitness
    p_explr: float = 0.5  # Wahrscheinlichkeit einer zufälligen Aktion beim Explorieren
    theta_mna: int = 2  # Mindestzahl verschiedener Aktionen im Match Set
    do_GA_subsumption: bool = True
    do_action_set_subsumption: bool = True

    def __post_init__(self) -> None:
        if self.N < self.theta_mna:
            raise ValueError("N muss mindestens theta_mna sein, sonst endet Covering nie.")
        for name in ("beta", "gamma", "chi", "mu", "delta", "p_hash", "p_explr"):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} muss zwischen 0 und 1 liegen.")
