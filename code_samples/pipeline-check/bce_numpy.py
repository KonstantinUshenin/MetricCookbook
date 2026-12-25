"""Binary cross-entropy for one example or a batch, in NumPy.

The loss is computed from the logit, so that it stays finite for predictions
close to 0 and 1.
"""

import numpy as np


def sigmoid(logit: np.ndarray) -> np.ndarray:
    """The probability of the positive class."""
    return 1.0 / (1.0 + np.exp(-logit))


def binary_cross_entropy(logit: np.ndarray, target: np.ndarray) -> np.ndarray:
    """The loss of each example, element by element.

    With the label ``y`` and the logit ``z`` the loss is
    ``-y * log(sigmoid(z)) - (1 - y) * log(1 - sigmoid(z))``. Written as
    ``log(1 + exp(z)) - y * z`` it has no logarithm of a number close to zero.
    """
    return np.logaddexp(0.0, logit) - target * logit
