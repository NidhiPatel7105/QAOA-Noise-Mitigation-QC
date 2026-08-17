"""
Builds a depolarizing + readout noise model for the AerSimulator.

We use a parametrized depolarizing model rather than pulling a live
IBM backend calibration snapshot, for two reasons:
  1. it runs fully offline (no IBM Quantum account / network dependency
     needed mid-project, which matters under a tight time budget)
  2. it gives us a clean noise "dial" (the scale_factor) to turn for the
     zero-noise-extrapolation experiment below

Error magnitudes are set in the ballpark of real NISQ superconducting
hardware (~0.1% single-qubit gate error, ~1% two-qubit gate error,
~2% readout error) — cite this design choice in your methodology
section and note it as a simplification vs. a hardware-calibrated model.
"""

from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

DEFAULT_1Q_ERROR = 0.001
DEFAULT_2Q_ERROR = 0.01
DEFAULT_READOUT_ERROR = 0.02


def build_noise_model(
    single_qubit_error: float = DEFAULT_1Q_ERROR,
    two_qubit_error: float = DEFAULT_2Q_ERROR,
    readout_error_rate: float = DEFAULT_READOUT_ERROR,
) -> NoiseModel:
    """Build a depolarizing + readout NoiseModel for AerSimulator."""
    noise_model = NoiseModel()

    error_1q = depolarizing_error(min(single_qubit_error, 0.75), 1)
    error_2q = depolarizing_error(min(two_qubit_error, 0.75), 2)

    noise_model.add_all_qubit_quantum_error(error_1q, ["h", "rx", "rz", "x", "sx"])
    noise_model.add_all_qubit_quantum_error(error_2q, ["cx"])

    p1given0 = readout_error_rate
    p0given1 = readout_error_rate
    readout_error = ReadoutError([[1 - p1given0, p1given0], [p0given1, 1 - p0given1]])
    noise_model.add_all_qubit_readout_error(readout_error)

    return noise_model


def scaled_noise_model(scale_factor: float) -> NoiseModel:
    """Build a noise model with gate error rates scaled by scale_factor.

    Used for zero-noise extrapolation: run the circuit at scale factors
    [1, 2, 3, ...] and extrapolate the resulting expectation values back
    to an effective scale factor of 0 (the noiseless limit). This is a
    simplified, simulator-only stand-in for real-hardware "unitary
    folding" ZNE, where you can't literally dial the noise level and
    instead fold gates (U -> U U^dagger U) to synthetically add noise.
    """
    return build_noise_model(
        single_qubit_error=DEFAULT_1Q_ERROR * scale_factor,
        two_qubit_error=DEFAULT_2Q_ERROR * scale_factor,
        readout_error_rate=DEFAULT_READOUT_ERROR,  # readout handled separately
    )
