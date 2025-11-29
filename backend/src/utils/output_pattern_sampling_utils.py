from enum import Enum


class NormUtilityType(str, Enum):
    """
    Available norm-based utility functions.
    """

    U_LEQ_M = "u_leq_M"
    U_GEQ_MU = "u_geq_mu"
    U_DECAY = "u_decay"
    U_SQUARE = "u_square"
    U_AREA_DECAY = "u_area_decay"
    U_FREQ_AREA_DECAY = "u_freq_area_decay"
    U_EXACT_L = "u_exact_l"


class NormUtilityFactory:
    """
    Factory for creating norm-based utility functions.
    """

    @staticmethod
    def create(u_norm: str, m: int, mu: int | None = None, alpha: float | None = None):
        """
        Create a norm-based utility function.

        Parameters:
            u_norm : str
                Type of utility function
            m : int
                Maximum norm (or exact norm for u_exact_l)
            mu : int, optional
                Minimum norm for range-based utilities
            alpha : float, optional
                Decay parameter for decay-based utilities
        """
        if u_norm == NormUtilityType.U_LEQ_M:
            return lambda norm: 1.0 if norm <= m else 0.0

        elif u_norm == NormUtilityType.U_GEQ_MU:
            _mu = mu if mu is not None else m
            return lambda norm: 1.0 if norm >= _mu else 0.0

        elif u_norm == NormUtilityType.U_DECAY:
            _alpha = alpha if alpha is not None else 0.5
            return lambda norm: _alpha**norm

        elif u_norm == NormUtilityType.U_SQUARE:
            return lambda norm: 1.0 / (norm + 1) ** 2

        elif u_norm == NormUtilityType.U_AREA_DECAY:
            _mu = mu if mu is not None else 1
            _alpha = alpha if alpha is not None else 0.5
            return lambda norm: (_alpha**norm) if _mu <= norm <= m else 0.0

        elif u_norm == NormUtilityType.U_FREQ_AREA_DECAY:
            _mu = mu if mu is not None else 1
            _alpha = alpha if alpha is not None else 0.5
            return lambda norm: (_alpha**norm) if _mu <= norm <= m else 0.0

        elif u_norm == NormUtilityType.U_EXACT_L:
            return lambda norm: 1.0 if norm == m else 0.0

        else:
            raise ValueError(f"Unknown utility type: {u_norm}")
