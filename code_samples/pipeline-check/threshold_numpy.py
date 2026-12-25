"""Precision and recall of a binary classifier at a decision threshold, in NumPy."""

import numpy as np


def precision_recall(
    scores: np.ndarray, targets: np.ndarray, threshold: float = 0.5
) -> tuple[float, float]:
    """Precision and recall after a score at or above ``threshold`` counts as a prediction of 1.

    Precision is the share of the predicted positives that are right. Recall is
    the share of the real positives that are found. Either is 0 when its share
    has nothing to divide by.
    """
    predicted = scores >= threshold
    positive = targets == 1
    true_positive = np.count_nonzero(predicted & positive)
    false_positive = np.count_nonzero(predicted & ~positive)
    false_negative = np.count_nonzero(~predicted & positive)
    if true_positive + false_positive:
        precision = true_positive / (true_positive + false_positive)
    else:
        precision = 0.0
    if true_positive + false_negative:
        recall = true_positive / (true_positive + false_negative)
    else:
        recall = 0.0
    return float(precision), float(recall)
