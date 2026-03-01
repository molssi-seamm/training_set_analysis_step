#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Tests for `training_set_analysis_step` package."""

import pytest  # noqa: F401
import training_set_analysis_step  # noqa: F401


def test_construction():
    """Just create an object and test its type."""
    result = training_set_analysis_step.TrainingSetAnalysis()
    assert str(type(result)) == (
        "<class 'training_set_analysis_step.training_set_analysis"
        ".TrainingSetAnalysis'>"
    )
