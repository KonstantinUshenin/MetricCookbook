"""Figure of the pipeline-check page: precision and recall against the decision threshold.

The build reads INPUTS and OUTPUTS without running this file, and runs the file
when an input is newer than an output. The figure uses the function of the code
sample that the page shows, on a small made-up data set.
"""

INPUTS = ["code_samples/pipeline-check/threshold_numpy.py"]
OUTPUTS = ["figures/pipeline-check/threshold_curve.svg"]

import runpy
from pathlib import Path

import numpy as np
import seaborn as sns
from matplotlib import pyplot as plt

SAMPLE = Path(__file__).resolve().parents[2] / INPUTS[0]
THRESHOLDS = np.linspace(0.01, 0.99, 99)


def scores_and_labels() -> tuple[np.ndarray, np.ndarray]:
    """Scores of 500 examples: the positives score high on average, the negatives low."""
    generator = np.random.default_rng(0)
    scores = np.concatenate(
        [generator.beta(5, 2, size=200), generator.beta(2, 5, size=300)]
    )
    labels = np.concatenate([np.ones(200), np.zeros(300)])
    return scores, labels


def main() -> None:
    precision_recall = runpy.run_path(str(SAMPLE))["precision_recall"]
    scores, labels = scores_and_labels()
    measured = [precision_recall(scores, labels, float(t)) for t in THRESHOLDS]
    precision = [pair[0] for pair in measured]
    recall = [pair[1] for pair in measured]

    sns.set_theme(style="whitegrid")
    _, ax = plt.subplots(figsize=(5.5, 3.2))
    ax.plot(THRESHOLDS, precision, color="#0072B2", label="precision")
    ax.plot(THRESHOLDS, recall, color="#D55E00", label="recall")
    ax.set_xlabel("Decision threshold")
    ax.set_ylabel("Value")
    ax.set_ylim(0, 1.02)
    ax.legend()
    ax.figure.savefig(
        OUTPUTS[0], format="svg", bbox_inches="tight", metadata={"Date": None}
    )
    plt.close(ax.figure)


if __name__ == "__main__":
    main()
