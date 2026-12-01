"""Empirical Bayes for any unit with an NB2 safety performance function.

mu = SPF rate x exposure, N = observed count (may be fractional), k = NB2 overdispersion:
w = 1 / (1 + k mu), N_EB = w mu + (1 - w) N, EB rate = N_EB / exposure.

Exposure is reference_km x years for corridors and years for intersections.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class EBEstimate:
    mu: float
    observed: float
    k: float
    w: float
    expected: float  # N_EB
    exposure: float

    @property
    def rate(self):
        return self.expected / self.exposure


def empirical_bayes(rate, observed, exposure, k):
    """rate: SPF accidents per unit of exposure; observed: count over that exposure."""
    observed = float(observed)
    if not all(math.isfinite(v) for v in (rate, observed, exposure, k)):
        raise ValueError('Finite values are required')
    if rate <= 0 or exposure <= 0 or observed < 0 or k < 0:
        raise ValueError('Positive rate and exposure and non-negative count and k are required')
    mu = rate * exposure
    w = 1.0 / (1.0 + k * mu)
    return EBEstimate(mu, observed, k, w, w * mu + (1.0 - w) * observed, exposure)
