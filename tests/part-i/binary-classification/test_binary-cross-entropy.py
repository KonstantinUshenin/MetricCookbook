"""Tests of the code shown on the page of binary-cross-entropy. Written by mc-code.

One test per property of the mathematics block: the value at a known point, the
behaviour at the ends, the symmetry, and that both files give the same value.
"""

import math
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
PATH = "part-i/binary-classification/binary-cross-entropy"
TORCH = runpy.run_path(str(ROOT / f"code_samples/{PATH}_torch.py"))["binary_cross_entropy"]
JAX = runpy.run_path(str(ROOT / f"code_samples/{PATH}_jax.py"))["binary_cross_entropy"]


def test_zero_logit_costs_log_two_for_either_label():
    for loss, make in ((TORCH, _torch), (JAX, _jax)):
        for label in (0.0, 1.0):
            assert math.isclose(float(loss(make([0.0]), make([label]))), math.log(2), rel_tol=1e-6)


def test_loss_is_finite_at_the_ends():
    for loss, make in ((TORCH, _torch), (JAX, _jax)):
        assert math.isfinite(float(loss(make([1000.0, -1000.0]), make([0.0, 1.0]))))
        assert float(loss(make([1000.0, -1000.0]), make([0.0, 1.0]))) == pytest.approx(1000.0)


def test_exchanging_the_labels_negates_the_logit():
    for loss, make in ((TORCH, _torch), (JAX, _jax)):
        for logit in (-3.0, -0.5, 0.0, 2.0):
            assert float(loss(make([logit]), make([1.0]))) == pytest.approx(
                float(loss(make([-logit]), make([0.0]))), rel_tol=1e-6
            )


def test_both_files_agree_on_the_same_input():
    logits, labels = [-2.0, -0.5, 0.0, 1.5, 4.0], [0.0, 1.0, 1.0, 0.0, 1.0]
    assert float(TORCH(_torch(logits), _torch(labels))) == pytest.approx(
        float(JAX(_jax(logits), _jax(labels))), rel_tol=1e-6
    )


def _torch(values):
    import torch

    return torch.tensor(values, dtype=torch.float64)


def _jax(values):
    import jax.numpy as jnp

    return jnp.array(values, dtype=jnp.float64)
