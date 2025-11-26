# -*- coding: utf-8 -*-

"""
training_set_analysis_step
A SEAMM plug-in for analyzing the data in training sets
"""

# Bring up the classes so that they appear to be directly in
# the training_set_analysis_step package.

from .training_set_analysis import TrainingSetAnalysis  # noqa: F401, E501
from .training_set_analysis_parameters import TrainingSetAnalysisParameters  # noqa: F401, E501
from .training_set_analysis_step import TrainingSetAnalysisStep  # noqa: F401, E501
from .tk_training_set_analysis import TkTrainingSetAnalysis  # noqa: F401, E501

from .metadata import metadata  # noqa: F401

# Handle versioneer
from ._version import get_versions

__author__ = "Paul Saxe"
__email__ = "psaxe@molssi.org"
versions = get_versions()
__version__ = versions["version"]
__git_revision__ = versions["full-revisionid"]
del get_versions, versions
