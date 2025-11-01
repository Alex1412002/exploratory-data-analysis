from typing import Union
from .apriori import AprioriMiner
from .prefixspan import PrefixSpanMiner, SequentialPattern
from .base import Pattern


class UnifiedPatternMiner:
    """
    Unified miner (applies appropriated algorithm: Apriori, PrefixSpan...)
    """

    def __init__(
        self,
        data_type: str = "auto",
        min_support: float = 0.01,
        max_length: int = None,
        algorithm: str = "auto",
    ):
        self.data_type = data_type
        self.min_support = min_support
        self.max_length = max_length
        self.algorithm = algorithm
        self.miner = None
        self.detected_type = None

    def fit(self, data: list[Union[list, tuple]]):
        """
        Execute la fouille de motifs sur les données.
        Détecte automatiquement le type et choisit l'algorithme approprié.
        """
        # Détecte le type de données si nécessaire
        if self.data_type == "auto":
            self.detected_type = self._detect_data_type(data)
        else:
            self.detected_type = self.data_type

        # Choisit et initialise l'algorithme approprié
        if self.algorithm == "auto":
            if self.detected_type == "sequential":
                algo = "prefixspan"
            else:
                algo = "apriori"
        else:
            algo = self.algorithm

        # Initialise le mineur
        if algo == "prefixspan":
            self.miner = PrefixSpanMiner(
                min_support=self.min_support, max_length=self.max_length
            )
            # Convertit en tuples si nécessaire
            data = [tuple(seq) if not isinstance(seq, tuple) else seq for seq in data]
        else:  # apriori
            self.miner = AprioriMiner(
                min_support=self.min_support, max_length=self.max_length
            )
            # Convertit en listes si nécessaire
            data = [
                list(trans) if not isinstance(trans, list) else trans for trans in data
            ]

        # Execute la fouille
        patterns = self.miner.fit(data)

        return patterns

    def _detect_data_type(self, data: list):
        """
        Détecte automatiquement si les données sont transactionnelles ou séquentielles.

        Heuristiques:
        - Si les données sont des tuples -> séquentiel
        - Si ordre semble important (items répétés) -> séquentiel
        - Sinon -> transactionnel

        Args:
            data: Liste de données à analyser

        Returns:
            'sequential' ou 'transactional'
        """
        if not data:
            return "transactional"

        # Vérifie le type des éléments
        first_element = data[0]
        if isinstance(first_element, tuple):
            return "sequential"

        # Vérifie s'il y a des duplications (indicateur de séquentiel)
        has_duplicates = False
        for item in data[: min(100, len(data))]:  # Échantillon des 100 premiers
            if len(item) != len(set(item)):
                has_duplicates = True
                break

        if has_duplicates:
            return "sequential"

        # Par défaut, considère comme transactionnel
        return "transactional"

    def get_patterns(self):
        """Retourne les motifs trouvés."""
        if self.miner is None:
            return []
        return self.miner.get_patterns()

    def get_statistics(self):
        """Retourne les statistiques de l'extraction."""
        if self.miner is None:
            return {}

        stats = self.miner.get_statistics()
        stats["detected_type"] = self.detected_type
        stats["algorithm_used"] = type(self.miner).__name__

        return stats

    def get_top_patterns(self, n: int = 10, by: str = "support"):
        """
        Retourne les n meilleurs motifs.

        Args:
            n: Nombre de motifs à retourner
            by: Critère de tri ('support' ou 'length')

        Returns:
            Liste des n meilleurs motifs
        """
        if self.miner is None:
            return []
        return self.miner.get_top_patterns(n, by)


def create_miner(
    data_type: str = "auto", min_support: float = 0.01, max_length: int = None
):
    """
    Factory function pour créer un mineur approprié.

    Args:
        data_type: Type de données ('transactional', 'sequential', ou 'auto')
        min_support: Support minimum
        max_length: Longueur maximale des motifs

    Returns:
        UnifiedPatternMiner configuré
    """
    return UnifiedPatternMiner(
        data_type=data_type, min_support=min_support, max_length=max_length
    )
