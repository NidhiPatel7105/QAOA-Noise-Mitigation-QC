"""
Zero-Noise Extrapolation (ZNE).

Standard ZNE runs the same circuit at several artificially amplified
noise levels and extrapolates the resulting expectation values back to
the zero-noise limit. On real hardware this amplification is done via
"unitary folding" (replacing U with U U^dagger U, U U^dagger U U^dagger U,
...) since you can't dial down a real device's physical noise. In this
simulator-based study, we instead scale the noise MODEL's error rates
directly via noise_models.scaled_noise_model — mathematically this
traces out the same family of noise levels, and is simpler and faster
to run within a tight time budget. Note this simplification explicitly
in your report's methodology and limitations sections.
"""

import numpy as np


def richardson_extrapolate(scale_factors: list[float], values: list[float], degree: int = 1):
    """Fit values vs. scale_factors and extrapolate to scale_factor = 0.

    Args:
        scale_factors: noise scale factors used, e.g. [1, 2, 3].
        values: measured expectation values (e.g. approximation ratio)
            at each scale factor.
        degree: polynomial fit degree. 1 (linear) is the standard,
            most robust choice for a small number of scale factors.

    Returns:
        (zero_noise_estimate, fit_coefficients)
    """
    if len(scale_factors) != len(values):
        raise ValueError("scale_factors and values must be the same length")
    if len(scale_factors) < degree + 1:
        raise ValueError("Need at least degree + 1 data points to fit")

    coeffs = np.polyfit(scale_factors, values, deg=degree)
    zero_noise_estimate = np.polyval(coeffs, 0)
    return float(zero_noise_estimate), coeffs
