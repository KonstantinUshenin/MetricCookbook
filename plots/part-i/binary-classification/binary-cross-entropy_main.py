"""Figures of the page of binary-cross-entropy: the interactive view of the loss.

The widget computes the two curves and every number in the browser, from the
definition of the page, so this script reads no code sample. It reads no input.
"""

INPUTS = []
OUTPUTS = ["figures/part-i/binary-classification/binary-cross-entropy_loss.html"]

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

WIDGET = """<div class="mc-binary-cross-entropy-widget">
<p>
  <label for="mc-binary-cross-entropy-slider">Probability of the label 1:</label>
  <output id="mc-binary-cross-entropy-probability"></output>
</p>
<input id="mc-binary-cross-entropy-slider" type="range" min="1" max="999" value="700"
       aria-label="Probability of the label 1, in thousandths">
<fieldset>
  <legend>True label</legend>
  <label><input type="radio" name="mc-binary-cross-entropy-label" value="1" checked> 1</label>
  <label><input type="radio" name="mc-binary-cross-entropy-label" value="0"> 0</label>
</fieldset>
<svg viewBox="0 0 440 240" width="440" height="240" role="img"
     aria-label="Binary cross entropy against the probability of the label 1, for both labels">
  <line x1="40" y1="200" x2="420" y2="200" stroke="currentColor" stroke-width="1"/>
  <line x1="40" y1="200" x2="40" y2="20" stroke="currentColor" stroke-width="1"/>
  <polyline id="mc-binary-cross-entropy-curve-1" fill="none" stroke="#0072B2" stroke-width="2"/>
  <polyline id="mc-binary-cross-entropy-curve-0" fill="none" stroke="#D55E00" stroke-width="2"/>
  <line id="mc-binary-cross-entropy-marker" x1="0" x2="0" y1="20" y2="200"
        stroke="currentColor" stroke-width="1" stroke-dasharray="4 3"/>
  <circle id="mc-binary-cross-entropy-point" r="4" fill="#0072B2"/>
  <text x="300" y="34" fill="#0072B2">label 1</text>
  <text x="80" y="34" fill="#D55E00">label 0</text>
</svg>
<table>
  <tr><th scope="row">p</th><td><output id="mc-binary-cross-entropy-p"></output></td></tr>
  <tr><th scope="row">y</th><td><output id="mc-binary-cross-entropy-y"></output></td></tr>
  <tr><th scope="row">log p</th><td><output id="mc-binary-cross-entropy-log-p"></output></td></tr>
  <tr><th scope="row">log (1 - p)</th><td><output id="mc-binary-cross-entropy-log-1-p"></output></td></tr>
  <tr><th scope="row">BCE(p, y)</th><td><output id="mc-binary-cross-entropy-loss"></output></td></tr>
  <tr><th scope="row">d BCE / d p = (p - y) / (p (1 - p))</th><td><output id="mc-binary-cross-entropy-gradient-p"></output></td></tr>
  <tr><th scope="row">d BCE / d z = p - y</th>
      <td><output id="mc-binary-cross-entropy-gradient-z"></output></td></tr>
</table>
<script>
(() => {
  const id = (name) => document.getElementById("mc-binary-cross-entropy-" + name);
  const slider = id("slider");
  const HIGHEST_LOSS_SHOWN = 7.0;
  const bce = (p, y) => -(y * Math.log(p) + (1 - y) * Math.log(1 - p));
  const show = (x) => String(Number(x.toPrecision(10)));
  const xOf = (p) => 40 + 380 * p;
  const yOf = (loss) => 200 - 180 / HIGHEST_LOSS_SHOWN * Math.min(loss, HIGHEST_LOSS_SHOWN);
  const points = (y) => {
    const list = [];
    for (let k = 1; k < 1000; k += 1) {
      const p = k / 1000;
      list.push(xOf(p).toFixed(1) + "," + yOf(bce(p, y)).toFixed(1));
    }
    return list.join(" ");
  };
  id("curve-1").setAttribute("points", points(1));
  id("curve-0").setAttribute("points", points(0));
  const update = () => {
    const p = Number(slider.value) / 1000;
    const y = Number(document.querySelector('input[name="mc-binary-cross-entropy-label"]:checked').value);
    const loss = bce(p, y);
    id("probability").textContent = show(p);
    id("p").textContent = show(p);
    id("y").textContent = String(y);
    id("log-p").textContent = show(Math.log(p));
    id("log-1-p").textContent = show(Math.log(1 - p));
    id("loss").textContent = show(loss);
    id("gradient-p").textContent = show((p - y) / (p * (1 - p)));
    id("gradient-z").textContent = show(p - y);
    id("marker").setAttribute("x1", xOf(p));
    id("marker").setAttribute("x2", xOf(p));
    const point = id("point");
    point.setAttribute("cx", xOf(p));
    point.setAttribute("cy", yOf(loss));
    point.setAttribute("fill", y === 1 ? "#0072B2" : "#D55E00");
  };
  slider.addEventListener("input", update);
  document.querySelectorAll('input[name="mc-binary-cross-entropy-label"]')
    .forEach((radio) => radio.addEventListener("change", update));
  update();
})();
</script>
</div>
"""


def main() -> None:
    """Write the widget."""
    (ROOT / OUTPUTS[0]).write_text(WIDGET, encoding="utf-8")


if __name__ == "__main__":
    main()
