"""The code shown on the pipeline-check page gives the right numbers."""

from __future__ import annotations

import runpy
from pathlib import Path
from typing import Any

import numpy as np
import pytest

SAMPLE = (
    Path(__file__).resolve().parents[2]
    / "code_samples"
    / "pipeline-check"
    / "bce_numpy.py"
)


@pytest.fixture(scope="module")
def bce() -> dict[str, Any]:
    """The code sample, loaded from its file as a dictionary of what it defines."""
    return runpy.run_path(str(SAMPLE))


def test_sigmoid_is_half_at_zero(bce: dict[str, Any]) -> None:
    sigmoid = bce["sigmoid"]
    assert sigmoid(np.array([0.0]))[0] == pytest.approx(0.5)
    assert sigmoid(np.array([-40.0, 40.0])) == pytest.approx([0.0, 1.0], abs=1e-12)


def test_equals_the_formula_with_logarithms_of_probabilities(bce: dict[str, Any]) -> None:
    probability = np.linspace(0.001, 0.999, 50)
    logit = np.log(probability / (1 - probability))
    for label in (0.0, 1.0):
        expected = -label * np.log(probability) - (1 - label) * np.log(1 - probability)
        found = bce["binary_cross_entropy"](logit, label * np.ones_like(logit))
        np.testing.assert_allclose(found, expected, rtol=1e-12)


def test_stays_finite_far_from_the_decision_boundary(bce: dict[str, Any]) -> None:
    loss = bce["binary_cross_entropy"](np.array([-1000.0, 1000.0]), np.ones(2))
    assert np.all(np.isfinite(loss))
    assert loss[0] == pytest.approx(1000.0)
    assert loss[1] == pytest.approx(0.0, abs=1e-12)


def test_is_symmetric_in_the_label(bce: dict[str, Any]) -> None:
    logit = np.linspace(-6, 6, 25)
    for the_label, the_other in ((1.0, 0.0), (0.0, 1.0)):
        for value in logit:
            same = bce["binary_cross_entropy"](np.array([value]), np.array([the_label]))
            flipped = bce["binary_cross_entropy"](np.array([-value]), np.array([the_other]))
            assert same[0] == pytest.approx(flipped[0], rel=1e-12)
