"""Binary cross entropy (BCE) in JAX.

`binary_cross_entropy` computes the mean loss of a batch, equation
`binary-cross-entropy-batch` of the page, from the definition in equation
`binary-cross-entropy-definition`. It takes logits and uses the form of equation
`binary-cross-entropy-logit`, `log(1 + exp(z)) - y z`, which stays finite at the ends.
"""

import jax

jax.config.update("jax_enable_x64", True)


def binary_cross_entropy(logit: jax.Array, target: jax.Array) -> jax.Array:
    """Mean loss over a batch, from the logit `z` and the label `y` (`0` or `1`).

    `logit` and `target` have the same shape; the result is one number.
    """
    return (jax.nn.softplus(logit) - target * logit).mean()
