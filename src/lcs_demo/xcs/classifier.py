"""Der Classifier (die Regel) von XCS."""

from dataclasses import dataclass, replace


@dataclass(eq=False)  # Vergleich nach Identität: Entfernen trifft genau diese Regel
class Classifier:
    """Regel „Bedingung → Aktion“ mit ihren Schätzwerten (Butz & Wilson: Classifier)."""

    condition: str  # C, Zeichen aus 0, 1, #
    action: int  # A
    prediction: float  # p, erwarteter Payoff
    error: float  # ε, mittlerer Vorhersagefehler
    fitness: float  # F, relative Genauigkeit
    experience: int  # exp, Zahl der Updates
    time_stamp: int  # ts, letzter GA in einem Action Set dieser Regel
    action_set_size: float  # as, geschätzte Größe ihrer Action Sets
    numerosity: int  # n, Zahl der zusammengefassten Mikro-Classifier

    def copy(self) -> "Classifier":
        return replace(self)
