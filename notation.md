# Shared notation

Every page uses these symbols for these quantities. A skill that writes
mathematics adds a symbol here when it needs one that is missing. A page that
uses a symbol differently says so in its own symbol table.

| Symbol | Meaning | Used by |
|---|---|---|
| $p$ | Probability the model gives to the label 1, $0 < p < 1$ | part-i/binary-classification/binary-cross-entropy |
| $y$ | The true label, $0$ or $1$ | part-i/binary-classification/binary-cross-entropy |
| $n$ | Number of examples in a batch | part-i/binary-classification/binary-cross-entropy |
| $L$ | Mean loss over a batch | part-i/binary-classification/binary-cross-entropy |
| $z$ | The logit, $z = \log \frac{p}{1 - p}$ | part-i/binary-classification/binary-cross-entropy |
| $\sigma$ | The sigmoid, $\sigma(z) = 1 / (1 + e^{-z})$ | part-i/binary-classification/binary-cross-entropy |
| $K$ | Number of classes, $K \ge 2$ | part-i/classification/cross-entropy |
| $c$ | Index of the true class, $1 \le c \le K$; $y_c = 1$ and $y_k = 0$ for $k \ne c$ | part-i/classification/cross-entropy |
