"""Figures of the pipeline-check page: the binary cross-entropy against the predicted probability.

The build reads INPUTS and OUTPUTS without running this file, and runs the file
when an input is newer than an output. Both figures use the function of the code
sample that the page shows.
"""

INPUTS = ["code_samples/pipeline-check/bce_numpy.py"]
OUTPUTS = [
    "figures/pipeline-check/bce_curve.svg",
    "figures/pipeline-check/interactive.html",
]

import runpy
from pathlib import Path
from string import Template

import numpy as np
import seaborn as sns
from matplotlib import pyplot as plt

SAMPLE = Path(__file__).resolve().parents[2] / INPUTS[0]
PROBABILITY = np.linspace(0.001, 0.999, 400)
BLUE = "#0072B2"  # the label 1
ORANGE = "#D55E00"  # the label 0
HIGHEST_LOSS_SHOWN = 6.0

WIDGET = Template(
    """<div class="mc-bce-widget">
<p>
  Predicted probability of the label 1:
  <output id="mc-bce-probability"></output>
</p>
<input id="mc-bce-slider" type="range" min="1" max="99" value="70"
       aria-label="Predicted probability of the label 1, in percent">
<p>
  Loss for the label 1: <output id="mc-bce-loss-1"></output><br>
  Loss for the label 0: <output id="mc-bce-loss-0"></output>
</p>
<svg viewBox="0 0 400 160" width="400" height="160" role="img"
     aria-label="Binary cross-entropy against the predicted probability">
  <polyline fill="none" stroke="$blue" stroke-width="2" points="$curve_one"/>
  <polyline fill="none" stroke="$orange" stroke-width="2" points="$curve_zero"/>
  <line id="mc-bce-marker" x1="280" x2="280" y1="0" y2="150" stroke="currentColor"
        stroke-width="1" stroke-dasharray="4 3"/>
</svg>
<script>
(() => {
  const slider = document.getElementById("mc-bce-slider");
  const probability = document.getElementById("mc-bce-probability");
  const lossOne = document.getElementById("mc-bce-loss-1");
  const lossZero = document.getElementById("mc-bce-loss-0");
  const marker = document.getElementById("mc-bce-marker");
  const show = () => {
    const p = Number(slider.value) / 100;
    probability.textContent = p.toFixed(2);
    lossOne.textContent = (-Math.log(p)).toFixed(3);
    lossZero.textContent = (-Math.log(1 - p)).toFixed(3);
    marker.setAttribute("x1", 400 * p);
    marker.setAttribute("x2", 400 * p);
  };
  slider.addEventListener("input", show);
  show();
})();
</script>
</div>
"""
)


def loss_against_probability() -> dict[int, np.ndarray]:
    """The loss for each label, computed by the function of the code sample."""
    bce = runpy.run_path(str(SAMPLE))
    logit = np.log(PROBABILITY / (1 - PROBABILITY))
    return {
        1: bce["binary_cross_entropy"](logit, np.ones_like(logit)),
        0: bce["binary_cross_entropy"](logit, np.zeros_like(logit)),
    }


def plot(loss: dict[int, np.ndarray]) -> None:
    """Write the static plot."""
    sns.set_theme(style="whitegrid")
    _, ax = plt.subplots(figsize=(5.5, 3.2))
    ax.plot(PROBABILITY, loss[1], color=BLUE, label="label 1")
    ax.plot(PROBABILITY, loss[0], color=ORANGE, label="label 0")
    ax.set_xlabel("Predicted probability of the label 1")
    ax.set_ylabel("Loss")
    ax.set_ylim(0, HIGHEST_LOSS_SHOWN)
    ax.legend()
    ax.figure.savefig(
        OUTPUTS[0], format="svg", bbox_inches="tight", metadata={"Date": None}
    )
    plt.close(ax.figure)


def widget(loss: dict[int, np.ndarray]) -> None:
    """Write the interactive widget: the two curves and a slider that moves a marker."""
    height = 150

    def points(values: np.ndarray) -> str:
        x = 400 * PROBABILITY
        y = np.maximum(height - height / HIGHEST_LOSS_SHOWN * values, 0.0)
        return " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(x, y, strict=True))

    text = WIDGET.substitute(
        blue=BLUE, orange=ORANGE, curve_one=points(loss[1]), curve_zero=points(loss[0])
    )
    Path(OUTPUTS[1]).write_text(text, encoding="utf-8")


def main() -> None:
    loss = loss_against_probability()
    plot(loss)
    widget(loss)


if __name__ == "__main__":
    main()
